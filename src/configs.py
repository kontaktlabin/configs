#!/usr/bin/env python3
import argparse
import configparser
import grp
import os
import pwd
import shutil
import socket
import subprocess
import sys
from pathlib import Path

# ── Configuration Constants ───────────────────────────────────────────────────
CONFIGS_DIR = Path(os.environ.get("CONFIGS_DIR", Path.home() / "ws/i/configs"))
CONFIGS_REPO_URL = "git@github.com:kontaktlabin/configs.git"

def get_hostname():
    """Get the current hostname, allowing for testing overrides."""
    return os.environ.get("TEST_HOSTNAME", socket.gethostname())

def host_name_for_map(map_file):
    """Derive the host profile name from a map file path (hosts/<name>/configs_map.cfg).

    Falls back to the local hostname when the path does not follow that layout.
    """
    path = Path(map_file)
    if path.name == "configs_map.cfg" and path.parent.name and path.parent.parent.name == "hosts":
        return path.parent.name
    return get_hostname()

# ── Path Expansion & Symbolic Serialization Helpers ─────────────────────────────
def expand_paths(raw_dest, raw_src=None):
    """Convert symbolic strings ($HOME) into explicit absolute paths."""
    dest = str(raw_dest).replace("$HOME", str(Path.home())).replace("$CONFIGS_DIR", str(CONFIGS_DIR))
    if raw_src is None:
        return Path(dest).absolute(), None
    src = str(raw_src).replace("$HOME", str(Path.home())).replace("$CONFIGS_DIR", str(CONFIGS_DIR))
    return Path(dest).absolute(), Path(src).absolute()

def serialize_paths(abs_dest, abs_src=None):
    """Convert absolute paths back into symbolic representations containing $HOME token flags."""
    home_str = str(Path.home())
    configs_dir_str = str(CONFIGS_DIR)
    
    raw_dest = str(abs_dest).replace(home_str, "$HOME").replace(configs_dir_str, "$CONFIGS_DIR")
    if abs_src is None:
        return raw_dest, None
    raw_src = str(abs_src).replace(home_str, "$HOME").replace(configs_dir_str, "$CONFIGS_DIR")
    return raw_dest, raw_src

def get_repo_src(abs_dest, host_name):
    """Derive the repository source path for a given absolute destination path."""
    try:
        rel_path = abs_dest.relative_to("/")
        return CONFIGS_DIR / "hosts" / host_name / rel_path
    except ValueError:
        return None

# ── Dynamic Target Map Resolution Core ──────────────────────────────────────────
def resolve_mapping_file(args, cmd):
    """Determine mapping file path via args.map, args.host, or hostname auto-detection."""
    map_val = getattr(args, 'map', None)
    if map_val:
        return Path(map_val).expanduser().absolute()

    host_val = getattr(args, 'host', None)
    if host_val:
        return (CONFIGS_DIR / "hosts" / host_val / "configs_map.cfg").absolute()

    # Contextual Auto-Detection Mode: Fallback lookup using active machine hostname
    current_host = get_hostname()
    host_map_path = CONFIGS_DIR / "hosts" / current_host / "configs_map.cfg"
    return host_map_path.absolute()

def ensure_env(map_file: Path):
    """Ensure host config directories and tracking files exist securely before reads/writes."""
    try:
        map_file.parent.mkdir(parents=True, exist_ok=True)
        if not map_file.exists():
            with open(map_file, 'w') as f:
                f.write("[mappings]\n")
    except OSError as e:
        print("❌ Critical Environment Failure: Unable to setup configuration directory. Error: " + str(e))
        sys.exit(1)

# ── Database Operations ────────────────────────────────────────────────────────
def load_maps(map_file: Path):
    """Load config mappings safely using standard python configparser engine."""
    ensure_env(map_file)
    config = configparser.ConfigParser(interpolation=None, allow_no_value=True)
    config.optionxform = str
    try:
        config.read(map_file)
    except configparser.Error as e:
        print("❌ Error: Database config layout parsing failed at " + str(map_file) + ". Error: " + str(e))
        sys.exit(1)
    return config

def map_add(abs_dest, metadata, map_file: Path):
    """Idempotently add a mapping rule directly to the configuration data file."""
    config = load_maps(map_file)
    raw_dest, _ = serialize_paths(abs_dest)
    
    if config.has_option("mappings", raw_dest):
        if config.get("mappings", raw_dest) == metadata:
            return
        print("🔄 Updating entry: " + raw_dest)
    
    try:
        if not config.has_section("mappings"):
            config.add_section("mappings")
        config.set("mappings", raw_dest, metadata)
        with open(map_file, 'w') as f:
            config.write(f)
        print("💾 Database: Saved metadata to " + str(map_file))
        print("   ↳ Target: " + raw_dest + "\n   ↳ Metadata: " + metadata)
    except OSError as e:
        print("❌ Error: Failed to write entry to configuration mapping file. Error: " + str(e))

def map_remove(abs_dest, map_file: Path):
    """Excise an existing tracking configuration entry entirely safely."""
    config = load_maps(map_file)
    raw_dest, _ = serialize_paths(abs_dest)
    
    if not config.has_option("mappings", raw_dest):
        return
    
    try:
        config.remove_option("mappings", raw_dest)
        with open(map_file, 'w') as f:
            config.write(f)
        print("🗑️  Database: Removed entry [" + raw_dest + "] from " + str(map_file))
    except OSError as e:
        print("❌ Error: Failed to drop entry from configuration mapping file. Error: " + str(e))

# ── Ownership Metadata Helpers ─────────────────────────────────────────────────
def format_metadata(st):
    """Render stat metadata as a triple: mode,user,group (names with numeric fallback)."""
    try:
        user = pwd.getpwuid(st.st_uid).pw_name
    except KeyError:
        user = str(st.st_uid)
    try:
        group = grp.getgrgid(st.st_gid).gr_name
    except KeyError:
        group = str(st.st_gid)
    return f"{oct(st.st_mode & 0o777)},{user},{group}"

def apply_metadata(abs_dest, metadata):
    """Apply a map ownership triple (mode,user,group) to a destination path.

    chmod is always attempted. chown is best-effort: it needs root privileges,
    so failures only produce a warning.
    """
    if not metadata:
        return
    parts = [p.strip() for p in metadata.split(",")]
    try:
        if parts and parts[0]:
            os.chmod(abs_dest, int(parts[0], 8))
    except (ValueError, OSError) as e:
        print(f"⚠️  Warning: Could not apply mode '{parts[0] if parts else '?'}' to {abs_dest}. Error: {e}")
    if len(parts) >= 2 and parts[1]:
        try:
            uid = pwd.getpwnam(parts[1]).pw_uid
            gid = pwd.getpwnam(parts[1]).pw_gid
            if len(parts) >= 3 and parts[2]:
                gid = grp.getgrnam(parts[2]).gr_gid
            os.chown(abs_dest, uid, gid)
        except (KeyError, OSError) as e:
            print(f"⚠️  Warning: Could not chown {abs_dest} to '{parts[1]}'. Error: {e}")

# ── Link Lifecycle Helpers ─────────────────────────────────────────────────────
def link_file(abs_dest, abs_src, desired_metadata=None):
    """Process file syncing, check for updates, handle interactive sdiff merges safely."""
    backup = Path(f"{abs_dest}.backup")
    print(f"DEBUG: link_file called with abs_dest={abs_dest}, abs_src={abs_src}, abs_src_exists={abs_src.exists()}")
    
    if not abs_src.exists():
        print("❌ Error: Cannot sync target. Repo source path does not exist!\\n   ↳ Missing: " + str(abs_src))
        return None
    
    if abs_dest.exists() and not abs_dest.is_symlink():
        print("⚠️  Conflict detected at destination: " + str(abs_dest))
        
        try:
            # Use -q for files and -qr for directories
            diff_cmd = ["diff", "-q", str(abs_src), str(abs_dest)]
            if abs_src.is_dir() or abs_dest.is_dir():
                diff_cmd.append("-r")
            
            diff_res = subprocess.run(diff_cmd, check=False, capture_output=True)
            
            if diff_res.returncode == 0:
                print("   ➜ Contents are identical. Skipping sync.")
                if desired_metadata:
                    apply_metadata(abs_dest, desired_metadata)
                st = os.stat(abs_dest)
                return desired_metadata or format_metadata(st)
            
            elif abs_dest.is_dir():
                print("   ❗ Directory contents differ. Moving local directory to backup and replacing...")
                if backup.exists() or backup.is_symlink():
                    if backup.is_dir() and not backup.is_symlink():
                        shutil.rmtree(backup)
                    else:
                        backup.unlink()
                shutil.move(abs_dest, backup)
                print("   ➜ Local directory moved to: " + str(backup))
            else:
                print("   ❗ Contents differ from repo asset. Launching interactive merge...")
                print("   " + "─" * 80)
                print("   Instructions: l = keep repo · r = keep local · eb = edit both")
                print("   " + "─" * 80)
                
                tmp_merge = subprocess.check_output(["mktemp"]).decode().strip()
                orig_backup = Path(f"{abs_src}.orig")
                shutil.copy(abs_src, orig_backup)
                print("   📦 Backup: Created temporary pre-merge safe copy at " + str(orig_backup))
    
                merge_success = False
                try:
                    print("   ❗ Launching native terminal merge session...")
                    status = os.system(f"sdiff -s -o '{tmp_merge}' '{abs_src}' '{abs_dest}'")
                    exit_code = os.WEXITSTATUS(status) if hasattr(os, "WEXITSTATUS") else status
    
                    if exit_code in (0, 1) and os.path.exists(tmp_merge) and os.path.getsize(tmp_merge) > 0:
                        shutil.move(tmp_merge, abs_src)
                        print("   ✅ Success: Merged results successfully written into repo file:\\n      ↳ " + str(abs_src))
                        merge_success = True
                    else:
                        print("   ❌ Warning: Merge session cancelled, exited, or empty. Repo asset untouched.")
                        if os.path.exists(tmp_merge): os.remove(tmp_merge)
                except (OSError, subprocess.SubprocessError) as merge_err:
                    print("   ❌ Warning: Structural merge execution failed. Error: " + str(merge_err))
                    if os.path.exists(tmp_merge): os.remove(tmp_merge)
    
                if merge_success:
                    print("   ➜ Moving existing local unlinked asset to backup destination:\\n      ↳ " + str(backup))
                    if backup.exists() or backup.is_symlink():
                        if backup.is_dir() and not backup.is_symlink():
                            shutil.rmtree(backup)
                        else:
                            backup.unlink()
                        shutil.move(abs_dest, backup)
                    print("   ✅ Local state backed up.")
                else:
                    print("   ❌ Aborting execution loop branch to protect unmerged local state settings.")
                    if orig_backup.exists(): orig_backup.unlink()
                    return None
        except Exception as e:  # noqa: BLE001 - defensive catch-all for conflict resolution
            print("❌ Error: Environment conflict resolution failure. Trace: " + str(e))
            return None
            
    try:
        abs_dest.parent.mkdir(parents=True, exist_ok=True)
        
        if abs_dest.exists():
            if abs_dest.is_symlink():
                abs_dest.unlink()
            elif abs_dest.is_dir():
                shutil.rmtree(abs_dest)
            else:
                abs_dest.unlink()
            
        if abs_src.is_dir():
            shutil.copytree(abs_src, abs_dest, dirs_exist_ok=True)
        else:
            shutil.copy2(abs_src, abs_dest)
            
        print("🔗 Copied file:\\n   ↳ Source: " + str(abs_src) + "\\n   ↳ Destination: " + str(abs_dest))

        if desired_metadata:
            apply_metadata(abs_dest, desired_metadata)
        st = os.stat(abs_dest)
        metadata = desired_metadata or format_metadata(st)
        return metadata
    except OSError as link_err:
        print("❌ Error: Failed to copy and link target. Error: " + str(link_err))
        return None

def restore_file(abs_dest):
    """Safely return configuration states to system defaults by stripping out active copies."""
    backup = Path(f"{abs_dest}.backup")
    try:
        if abs_dest.exists():
            if abs_dest.is_symlink():
                abs_dest.unlink()
            elif abs_dest.is_dir():
                shutil.rmtree(abs_dest)
            else:
                abs_dest.unlink()
            
            print("   🗑️  Removed active configuration copy at " + str(abs_dest))
            
            if backup.exists():
                shutil.move(backup, abs_dest)
                print("   ⏪ Backup Swapped: Reconstituted local configuration using backup:\\n      ↳ " + str(abs_dest))
            else:
                print("   ℹ️  No backup found for " + str(abs_dest) + ".")
        else:
            print("   ℹ️  Skip: Path [" + str(abs_dest) + "] does not exist.")
    except OSError as e:
        print("❌ Error: System path restoration fault encountered for reference target " + str(abs_dest) + ". Error: " + str(e))

def prompt_structured_hostname():
    """Interactively build a structured hostname following the convention:
    domain-form-device-purpose-number (e.g., hm-dst-rpi5-nas-001)
    """
    print("\n🏗️  Interactive Hostname Builder")
    print("Convention format: <domain>-<form>-<device>-<purpose>-<number>")
    
    domain = input("  ↳ Enter domain (e.g., hm, office): ").strip() or "hm"
    form = input("  ↳ Enter form factor/location (e.g., dst, lap, srv): ").strip() or "dst"
    device = input("  ↳ Enter device type (e.g., rpi5, x86, vm): ").strip() or "generic"
    purpose = input("  ↳ Enter purpose (e.g., nas, dev, workstation): ").strip() or "general"
    number = input("  ↳ Enter sequence number (e.g., 001): ").strip() or "001"
    
    constructed = f"{domain}-{form}-{device}-{purpose}-{number}"
    print("✅ Generated Hostname: [" + constructed + "]\n")
    return constructed

def mkarch_build_iso(host, config, usb=None):
    build_dir = Path.home() / f"archiso-{host}"
    profile_dir = build_dir / "profile"
    airootfs = profile_dir / "airootfs"
    
    print("Checking for archiso environment dependency...")
    subprocess.run(["sudo", "pacman", "-S", "--needed", "--noconfirm", "archiso"], check=True)
    
    if build_dir.exists():
        shutil.rmtree(build_dir)
    build_dir.mkdir(parents=True, exist_ok=True)
    
    print("Cloning base profile metadata...")
    shutil.copytree("/usr/share/archiso/configs/releng", profile_dir, dirs_exist_ok=True)
    
    # 1. Inject custom packages from [mkarch.packages]
    if "mkarch.packages" in config:
        pkgs = list(config["mkarch.packages"].keys())
        if pkgs:
            packages_file = profile_dir / "packages.x86_64"
            with open(packages_file, "a") as f:
                f.write("\n" + "\n".join(pkgs) + "\n")
    
    # Target configuration folders inside ISO
    networkd_dir = airootfs / "etc/systemd/network"
    nm_dir = airootfs / "etc/NetworkManager/system-connections"
    wants_dir = airootfs / "etc/systemd/system/multi-user.target.wants"
    
    networkd_dir.mkdir(parents=True, exist_ok=True)
    nm_dir.mkdir(parents=True, exist_ok=True)
    wants_dir.mkdir(parents=True, exist_ok=True)
    
    def enable_service(name):
        target = wants_dir / name
        source = Path(f"/usr/lib/systemd/system/{name}")
        if target.exists() or target.is_symlink():
            target.unlink()
        target.symlink_to(source)
    
    enable_networkd = False
    enable_nm = False
    
    # 2. Iterate and build individual network configurations
    for section in config.sections():
        if not section.startswith("mkarch.network."):
            continue
    
        # Extract net name (e.g. "office" or "home")
        net_name = section.replace("mkarch.network.", "")
        net_section = config[section]
    
        net_type = net_section.get("type", "static").lower()
        iface = net_section.get("interface", "en*")
    
        if net_type == "dhcp":
            print("Configuring DHCP via NetworkManager for profile: " + net_name)
            enable_nm = True
            conn_file = nm_dir / f"{net_name}.nmconnection"
            conn_file.write_text(f"[connection]\nid={net_name}\ntype=ethernet\ninterface-name={iface}\n\n[ethernet]\n\n[ipv4]\nmethod=auto\n\n[ipv6]\nmethod=auto")
            os.chmod(conn_file, 0o600)
        else:
            print("Configuring Static via systemd-networkd for profile: " + net_name)
            enable_networkd = True
            ip = net_section.get("ip")
            gw = net_section.get("gateway")
            dns = net_section.get("dns", "1.1.1.1")
    
            if not ip or not gw:
                print("Error: Static sub-profile [" + section + "] requires 'ip' and 'gateway'.")
                sys.exit(1)
    
            net_file = networkd_dir / f"10-{net_name}.network"
            net_file.write_text(f"[Match]\nName={iface}\n\n[Network]\nAddress={ip}\nGateway={gw}\nDNS={dns}")
    
    # Symlink required daemons
    if enable_networkd:
        enable_service("systemd-networkd.service")
        enable_service("systemd-resolved.service")
    if enable_nm:
        enable_service("NetworkManager.service")
    
    # 3. Configure system hostname identity
    hostname_dir = airootfs / "etc"
    hostname_dir.mkdir(parents=True, exist_ok=True)
    (hostname_dir / "hostname").write_text(f"{host}\n")
    
    # 4. Generate build ISO
    out_dir = build_dir / "out"
    work_dir = build_dir / "work"
    out_dir.mkdir(parents=True, exist_ok=True)
    
    print("Compiling customized ISO target via mkarchiso...")
    subprocess.run(["mkarchiso", "-v",
        "-w", str(work_dir),
        "-o", str(out_dir),
        str(profile_dir)], check=True)
    
    iso_path = next(out_dir.glob("*.iso"), None)
    if not iso_path:
        print("Error: Automated compilation target missing.")
        sys.exit(1)
    print("Success! Built target iso located at: " + str(iso_path))
    
    # 5. Native hardware sync
    if usb:
        print("Deploying block layer payload directly onto " + str(usb) + "...")
        subprocess.run(["sudo", "dd", f"if={iso_path}", f"of={usb}",
            "bs=4M", "status=progress", "conv=fsync"], check=True)
        print("Device image write complete.")
    
def update_repository_with_remote():
    git_dir = CONFIGS_DIR / ".git"
    try:
        if git_dir.is_dir():
            print("🔄 Repository exists. Enforcing SSH Remote URL structure...")
            subprocess.run(["git", "-C", str(CONFIGS_DIR), "remote", "set-url", "origin", CONFIGS_REPO_URL], check=True)
    
            print("📥 Pulling latest upstream code modifications...\n   ↳ Target: " + str(CONFIGS_DIR))
            subprocess.run(["git", "-C", str(CONFIGS_DIR), "pull", "--rebase", "--autostash"], check=True)
        else:
            print("✨ Target directory is untracked. Checking remote repository connection...")
            clone_res = subprocess.run(["git", "clone", CONFIGS_REPO_URL, str(CONFIGS_DIR)], check=False)
    
            if clone_res.returncode != 0:
                print("⚠️  Upstream repository cloning failed (does not exist or unauthorized).")
                print("🔧 Creating a brand new local repository context at " + str(CONFIGS_DIR) + "...")
                CONFIGS_DIR.mkdir(parents=True, exist_ok=True)
                subprocess.run(["git", "init", "-b", "main",  str(CONFIGS_DIR)], check=True)
                subprocess.run(["git", "-C", str(CONFIGS_DIR), "remote", "add", "origin", CONFIGS_REPO_URL], check=True)
                print("✅ Repository initialized locally with origin configured to: " + CONFIGS_REPO_URL)
    except subprocess.CalledProcessError as git_err:
        print("❌ Error: Git execution management runtime error: " + str(git_err))
    
# ── Subcommand Handlers ────────────────────────────────────────────────────────

def seed_mirror_tree(src_dir: Path, dst_dir: Path) -> int:
    """Copy content files from a source host mirror dir into the target one.

    Existing files in the target are never overwritten, so seeding is idempotent
    and safe to re-run. Returns the number of files copied.
    """
    count = 0
    if not src_dir.is_dir():
        return count
    for src_file in sorted(src_dir.rglob("*")):
        if not src_file.is_file():
            continue
        rel = src_file.relative_to(src_dir)
        if rel == Path("configs_map.cfg"):
            continue  # the mapping database is seeded entry-wise, not by file copy
        dst_file = dst_dir / rel
        if dst_file.exists():
            continue
        dst_file.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src_file, dst_file)
        count += 1
    return count

def seed_host_profile(source_host, target_host):
    """Seed a new host profile from an existing one.

    Copies only the [mappings] section (entries keep $HOME tokens, so they stay
    portable) plus the mirror content tree. Other sections (e.g., mkarch.*) are
    intentionally not copied: they carry host-specific network and package data.
    """
    src_dir = CONFIGS_DIR / "hosts" / source_host
    src_map = src_dir / "configs_map.cfg"
    dst_dir = CONFIGS_DIR / "hosts" / target_host
    dst_map = dst_dir / "configs_map.cfg"

    if not src_map.is_file():
        print("❌ Error: Source profile not found: hosts/" + source_host + "/configs_map.cfg")
        sys.exit(1)

    src_config = load_maps(src_map)
    dst_config = load_maps(dst_map)

    if src_config.has_section("mappings"):
        if not dst_config.has_section("mappings"):
            dst_config.add_section("mappings")
        copied = 0
        for key, value in src_config.items("mappings"):
            if dst_config.has_option("mappings", key):
                if dst_config.get("mappings", key) != value:
                    print("⚠️  Warning: Entry differs, keeping local value: " + key)
                continue
            dst_config.set("mappings", key, value)
            copied += 1
        with open(dst_map, 'w') as f:
            dst_config.write(f)
        print("   🌱 Seeded " + str(copied) + " mapping entry(ies) from hosts/" + source_host)
    else:
        print("   ℹ️  Source profile has no [mappings] section; nothing to seed.")

    copied_files = seed_mirror_tree(src_dir, dst_dir)
    print("   📦 Seeded " + str(copied_files) + " mirror file(s) into hosts/" + target_host + "/")

def handle_init(args):
    update_repository_with_remote()
    target_host = args.host or get_hostname()
    from_host = getattr(args, 'from_host', None)

    if args.interactive:
        target_host = prompt_structured_hostname()

    host_dir = CONFIGS_DIR / "hosts" / target_host
    map_file = host_dir / "configs_map.cfg"
    org_file = host_dir / "readme.org"
    example_source = CONFIGS_DIR / "hosts" / "example-host.org"
    
    print("🚀 Bootstrapping infrastructure profile for system host: [" + target_host + "]")
    if from_host:
        if from_host == target_host:
            print("⚠️  Warning: --from-host equals target host; skipping seeding.")
            from_host = None
        else:
            src_map_check = CONFIGS_DIR / "hosts" / from_host / "configs_map.cfg"
            if not src_map_check.is_file():
                print("❌ Error: Source profile not found: hosts/" + from_host + "/configs_map.cfg")
                sys.exit(1)

    try:
        host_dir.mkdir(parents=True, exist_ok=True)
        if not map_file.exists():
            with open(map_file, 'w') as f:
                f.write("[mappings]\n")
            print("   📄 Created structural mapping index file: hosts/" + target_host + "/configs_map.cfg")
        else:
            print("   ⚠️  Skipping index creation: hosts/" + target_host + "/configs_map.cfg already exists.")
    
        if not org_file.exists():
            if example_source.is_file():
                shutil.copy(example_source, org_file)
                print("   📥 Cloned playbook from example blueprint: hosts/" + target_host + "/readme.org")
            else:
                print("   ⚠️  Notice: Custom baseline reference playbook layout not found at " + example_source.name + ".")
                with open(org_file, 'w') as f:
                    f.write("*" + target_host.upper() + " Configuration Document\n")
        else:
            print("   ⚠️  Skipping playbook creation: hosts/" + target_host + "/readme.org already exists.")

        if from_host:
            seed_host_profile(from_host, target_host)

        print("✅ Host configuration files successfully generated for entry environment: hosts/" + target_host + "/")
    except OSError as e:
        print("❌ Error: Failed to write configuration workspace files securely. Error: " + str(e))
        sys.exit(1)

def handle_push(args):
    map_file = resolve_mapping_file(args, "push")
    host_name = host_name_for_map(map_file)
    
    if not map_file.exists():
        print("❌ Error: Map profile missing. Run 'configs init' first.")
        sys.exit(1)
    
    print("⚙️  Active Profile Manifest: " + str(map_file))
    config = load_maps(map_file)
    if config.has_section("mappings"):
        for raw_dest, metadata in config.items("mappings"):
            print("─" * 80)
            abs_dest, _ = expand_paths(raw_dest)
            abs_src = get_repo_src(abs_dest, host_name)
            if not abs_src:
                print("❌ Error: Could not derive repo mirror path for " + raw_dest)
                continue
            metadata = link_file(abs_dest, abs_src, desired_metadata=metadata)
            if metadata:
                map_add(abs_dest, metadata, map_file)

def handle_pull(args):
    """Pull drift from tracked host files back into the repository mirror."""
    map_file = resolve_mapping_file(args, "pull")
    host_name = host_name_for_map(map_file)
    dry_run = getattr(args, "dry_run", False)

    if not map_file.exists():
        print("❌ Error: Map profile missing. Run 'configs init' first.")
        sys.exit(1)

    print("⚙️  Active Profile Manifest: " + str(map_file))
    if dry_run:
        print("🔍 DRY RUN: Repository files will not be modified.")
    config = load_maps(map_file)
    c_total, c_synced, c_collected, c_dirs, c_missing = 0, 0, 0, 0, 0

    if config.has_section("mappings"):
        for raw_dest, _ in sorted(config.items("mappings")):
            c_total += 1
            abs_dest, _ = expand_paths(raw_dest)
            abs_src = get_repo_src(abs_dest, host_name)

            # Host asset missing: skip and report. Never delete the repo copy.
            if not abs_dest.exists():
                print("─" * 80)
                print("   ⚠️  Host asset missing, skipping (repo copy preserved): " + str(abs_dest))
                c_missing += 1
                continue

            if not abs_src:
                print("─" * 80)
                print("❌ Error: Could not derive repo mirror path for " + raw_dest)
                continue

            # Directory entries cannot be sdiff-merged: replace repo tree with host tree.
            if abs_dest.is_dir() or abs_src.is_dir():
                diff_res = subprocess.run(["diff", "-qr", str(abs_src), str(abs_dest)],
                                          check=False, capture_output=True)
                if diff_res.returncode == 0:
                    continue
                print("─" * 80)
                if dry_run:
                    print("   ⚠️  Directory contents differ (dry run: no changes made): " + str(abs_dest))
                    c_collected += 1
                else:
                    print("   ❗ Directory contents differ. Replacing repo tree with host tree...")
                    try:
                        shutil.copytree(abs_dest, abs_src, dirs_exist_ok=True)
                        print("   ✅ Collected directory into repo: " + str(abs_src))
                        c_dirs += 1
                    except OSError as dir_err:
                        print("   ❌ Error: Failed to collect directory. " + str(dir_err))
                continue

            # Tracked file missing from repo mirror: pull host content in.
            if not abs_src.exists():
                print("─" * 80)
                if dry_run:
                    print("   ⚠️  Repo mirror missing, would collect host file (dry run: no change): " + str(abs_dest))
                    c_collected += 1
                else:
                    try:
                        abs_src.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(abs_dest, abs_src)
                        print("   ✅ Collected new host file into repo mirror: " + str(abs_src))
                        c_collected += 1
                    except OSError as copy_err:
                        print("   ❌ Error: Failed to collect host file. " + str(copy_err))
                continue

            # File contents identical: nothing to do.
            try:
                with open(abs_dest, 'rb') as f_host, open(abs_src, 'rb') as f_repo:
                    if f_host.read() == f_repo.read():
                        c_synced += 1
                        continue
            except OSError as cmp_err:
                print("─" * 80)
                print("   ❌ Error: Failed comparing host and repo assets. " + str(cmp_err))
                continue

            # File contents differ: interactive sdiff merge (repo left, host right).
            print("─" * 80)
            print("   ❗ Contents differ from repo asset: " + str(abs_dest))
            print("   Instructions: l = keep repo · r = take host · eb = edit both · q = cancel")
            print("   " + "─" * 80)

            if dry_run:
                print("   🔍 DRY RUN: Would open sdiff merge session for " + str(abs_src))
                c_collected += 1
                continue

            tmp_merge = subprocess.check_output(["mktemp"]).decode().strip()
            orig_backup = Path(f"{abs_src}.orig")
            shutil.copy(abs_src, orig_backup)
            print("   📦 Backup: Created temporary pre-merge safe copy at " + str(orig_backup))

            merge_success = False
            try:
                print("   ❗ Launching native terminal merge session...")
                status = os.system(f"sdiff -s -o '{tmp_merge}' '{abs_src}' '{abs_dest}'")
                exit_code = os.WEXITSTATUS(status) if hasattr(os, "WEXITSTATUS") else status

                if exit_code in (0, 1) and os.path.exists(tmp_merge) and os.path.getsize(tmp_merge) > 0:
                    shutil.move(tmp_merge, abs_src)
                    print("   ✅ Success: Host changes collected into repo file:\n      ↳ " + str(abs_src))
                    merge_success = True
                else:
                    print("   ❌ Warning: Merge session cancelled, exited, or empty. Repo asset untouched.")
                    if os.path.exists(tmp_merge): os.remove(tmp_merge)
            except (OSError, subprocess.SubprocessError) as merge_err:
                print("   ❌ Warning: Structural merge execution failed. Error: " + str(merge_err))
                if os.path.exists(tmp_merge): os.remove(tmp_merge)

            if orig_backup.exists(): orig_backup.unlink()
            if merge_success:
                c_collected += 1

    print("─" * 120)
    print(f"📊 PULL SUMMARY: Total: {c_total}  |  Synced: {c_synced}  |  Pulled: {c_collected}  |  Dirs Updated: {c_dirs}  |  Host Missing: {c_missing}\n")

def handle_add(args):
    abs_dest, _ = expand_paths(Path(args.target).expanduser())
    map_file = resolve_mapping_file(args, "add")
    abs_src = get_repo_src(abs_dest, host_name_for_map(map_file))
    
    if not abs_src:
        print("❌ Error: Cannot add " + str(abs_dest) + ". It's outside the root '/' mirror system.")
        return
    
    print("🚀 Adding " + str(abs_dest) + " to host profile...")
    abs_src.parent.mkdir(parents=True, exist_ok=True)
    try:
        if abs_dest.is_dir():
            shutil.copytree(abs_dest, abs_src, dirs_exist_ok=True)
        else:
            shutil.copy2(abs_dest, abs_src)
        print("   ↳ Copied to repository mirror: " + str(abs_src))
    except OSError as e:
        print("❌ Error: Failed to import asset into repository. " + str(e))
        return
    
    metadata = link_file(abs_dest, abs_src)
    if metadata:
        map_add(abs_dest, metadata, map_file)

def handle_status(args):
    map_file = resolve_mapping_file(args, "status")
    host_name = host_name_for_map(map_file)
    
    if not map_file.exists():
        print("❌ Error: Missing configuration target file context layout profiles.")
        sys.exit(1)
    
    print("⚙️  Active Profile Manifest: " + str(map_file))
    config = load_maps(map_file)
    c_ok, c_diff, c_miss, c_error, c_total = 0, 0, 0, 0, 0
    
    print("─" * 120)
    print(f"TARGET EXPANSION ($HOME):{'':<50} ➡️  REPO SOURCE PATH:{'':<50} [STATUS]")
    print("─" * 120)
    
    if config.has_section("mappings"):
        for raw_dest, _ in sorted(config.items("mappings")):
            c_total += 1
            abs_dest, _ = expand_paths(raw_dest)
            abs_src = get_repo_src(abs_dest, host_name)
            
            status = ""
            if not abs_src or not abs_src.exists():
                status = "❌ REPO ERROR"
                c_error += 1
            elif not abs_dest.exists():
                status = "❌ MISSING"
                c_miss += 1
            else:
                try:
                    if abs_dest.is_dir():
                        status = "✅ SYNCED (DIR)"
                        c_ok += 1
                    else:
                        with open(abs_dest, 'rb') as f1, open(abs_src, 'rb') as f2:
                            if f1.read() == f2.read():
                                status = "✅ SYNCED"
                                c_ok += 1
                            else:
                                status = "⚠️  OUT OF SYNC"
                                c_diff += 1
                except OSError:
                    status = "❌ ERROR (OSError)"
                    c_error += 1
                except Exception:  # noqa: BLE001
                    status = "❌ ERROR (Unknown)"
                    c_error += 1
            
            print(f"{raw_dest:<50}     {abs_src or 'N/A'!s:<50} [{status}]")
    
    print("─" * 120)
    print(f"📊 METRICS SUMMARY: Total: {c_total}  |  Synced: {c_ok}  |  Out of Sync: {c_diff}  |  Missing: {c_miss}  |  Repo Errors: {c_error}\n")

def handle_forget(args):
    map_file = resolve_mapping_file(args, "forget")
    
    if args.all:
        print("🔓 Tearing down active environments and restoring file backups...")
        config = load_maps(map_file)
        if config.has_section("mappings"):
            for raw_dest, _ in config.items("mappings"):
                abs_dest, _ = expand_paths(raw_dest)
                print("─" * 80)
                try:
                    map_remove(abs_dest, map_file)
                    restore_file(abs_dest)
                except (OSError, subprocess.SubprocessError) as e:
                    print("❌ Error: Failed processing teardown on bulk item loop branch: " + str(e))
        return
    
    abs_dest, _ = expand_paths(Path(args.target).expanduser())
    print("🎬 Executing teardown sequence for path: " + str(abs_dest))
    try:
        map_remove(abs_dest, map_file)
        restore_file(abs_dest)
        print("✅ Success: Fully untracked and restored " + str(abs_dest))
    except (OSError, subprocess.SubprocessError) as e:
        print("❌ Error: Catastrophic failure during teardown sequence. Trace: " + str(e))
        sys.exit(1)

def handle_edit(args):
    abs_dest, _ = expand_paths(Path(args.target).expanduser())
    map_file = resolve_mapping_file(args, "edit")
    abs_src = get_repo_src(abs_dest, host_name_for_map(map_file))
    
    if abs_src and abs_src.exists():
        editor = os.environ.get("EDITOR", "nano")
        print("📝 Editing (repo version): " + str(abs_src))
        subprocess.run([editor, str(abs_src)], check=False)
    else:
        print("❌ Error: " + str(abs_dest) + " is not managed by the repository.")

def handle_diff(args):
    
    if args.target:
        abs_dest, _ = expand_paths(Path(args.target).expanduser())
        map_file = resolve_mapping_file(args, "diff")
        abs_src = get_repo_src(abs_dest, host_name_for_map(map_file))
        if not abs_src or not abs_src.exists():
            print("❌ Error: " + args.target + " is not managed by the repository.")
            return
        print("🔍 Diffing: " + str(abs_dest) + " <-> " + str(abs_src))
        subprocess.run(["diff", "-u", str(abs_src), str(abs_dest)], check=False)
    else:
        map_file = resolve_mapping_file(args, "diff")
        host_name = host_name_for_map(map_file)
        if not map_file.exists():
            print("❌ Error: Map profile missing. Run 'configs init' first.")
            return
        
        config = load_maps(map_file)
        if not config.has_section("mappings"):
            print("ℹ️ No managed files found in this profile.")
            return
            
        print("🔍 Diffing all managed files in profile: " + str(map_file))
        print("─" * 80)
        for raw_dest, _ in sorted(config.items("mappings")):
            abs_dest, _ = expand_paths(raw_dest)
            abs_src = get_repo_src(abs_dest, host_name)
            if abs_src and abs_src.exists() and abs_dest.exists():
                print("\n--- " + raw_dest + " ---")
                subprocess.run(["diff", "-u", str(abs_src), str(abs_dest)], check=False)
            elif not abs_dest.exists():
                print("\n--- " + raw_dest + " (MISSING ON HOST) ---")
            else:
                print("\n--- " + raw_dest + " (REPO MISSING) ---")
        print("─" * 80)

def handle_link(args):
    abs_src, _ = expand_paths(Path(args.repo).expanduser())
    abs_dest, _ = expand_paths(Path(args.target).expanduser())
    
    class DummyArgs: pass
    da = DummyArgs()
    da.map = args.map
    da.host = getattr(args, 'host', None)
    map_file = resolve_mapping_file(da, "link")

    print("🎬 Explicitly registering link process...\n   ↳ Real Repo Path: " + str(abs_src) + "\n   ↳ Real Home Path: " + str(abs_dest))

    if abs_dest.exists() and not abs_dest.is_symlink() and not abs_src.exists():
        print("📥 Importing local untracked configuration into repository workspace...")
        try:
            abs_src.parent.mkdir(parents=True, exist_ok=True)
            if abs_dest.is_dir():
                shutil.copytree(abs_dest, abs_src)
            else:
                shutil.copy(abs_dest, abs_src)
            print("   ↳ Copied local configuration to: " + str(abs_src))
        except OSError as e:
            print("❌ Error: Failed to import asset into repository. " + str(e))
            sys.exit(1)

    config = load_maps(map_file)
    raw_dest, _ = serialize_paths(abs_dest)
    desired = config.get("mappings", raw_dest) if config.has_option("mappings", raw_dest) else None
    metadata = link_file(abs_dest, abs_src, desired_metadata=desired)
    if metadata:
        map_add(abs_dest, metadata, map_file)

def handle_update(args):
    update_repository_with_remote()
    print("🔄 Initializing automatic push after update...")
    handle_push(args)

def handle_mkarch(args):
    map_file = resolve_mapping_file(args, "mkarch")
    host_name = host_name_for_map(map_file)
    
    if not map_file.exists():
        print("❌ Error: Map profile missing. Run 'configs init' first.")
        sys.exit(1)
    
    config = load_maps(map_file)
    mkarch_build_iso(host_name, config, usb=args.usb)

# ── PKGBUILD Building ───────────────────────────────────────────────────────────
def handle_build(args):
    pkgs_dir = CONFIGS_DIR / "pkgs"
    repos_dir = CONFIGS_DIR / "repos" / "stones"

    available = []
    if pkgs_dir.exists():
        available = sorted(p.name for p in pkgs_dir.iterdir() if (p / "PKGBUILD").exists())

    if args.all:
        selected = available
    elif args.name:
        selected = [args.name] if args.name in available else []
    else:
        selected = []

    if not selected:
        if available:
            print("❌ Error: specify a package name or --all. Available: " + ", ".join(available))
        else:
            print("❌ Error: no packages found under " + str(pkgs_dir))
        sys.exit(1)

    repos_dir.mkdir(parents=True, exist_ok=True)
    srcdest = CONFIGS_DIR / "repos" / ".cache" / "src"
    srcdest.mkdir(parents=True, exist_ok=True)
    built = []
    for name in selected:
        pkg_dir = pkgs_dir / name
        print("🔨 Building " + name + " ...")
        subprocess.run(["makepkg", "-sf"], cwd=pkg_dir, check=True,
                       env={**os.environ, "SRCDEST": str(srcdest)})
        for artifact in pkg_dir.glob("*.pkg.tar.*"):
            dest = repos_dir / artifact.name
            if dest.exists():
                dest.unlink()
            shutil.move(str(artifact), repos_dir)
            built.append(artifact.name)
        shutil.rmtree(pkg_dir / "src", ignore_errors=True)
        shutil.rmtree(pkg_dir / "pkg", ignore_errors=True)

    if built:
        db = repos_dir / "stones.db.tar.zst"
        subprocess.run(["repo-add", str(db)] + [str(repos_dir / b) for b in built], check=True)

    print("✅ Built " + str(len(built)) + " package(s) into " + str(repos_dir))
    print("👉 Refresh the database: sudo pacman -Sy")

# ── App Execution Orchestrator ──────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        prog="configs",
        description="Dotfile manager inspired by chezmoi (copy-based)"
    )
    subparsers = parser.add_subparsers(dest="cmd", help="Available subcommands")

    # init
    init_p = subparsers.add_parser("init", help="Bootstrap a new host profile")
    init_p.add_argument("--host", help="Specify hostname")
    init_p.add_argument("--from-host", dest="from_host", help="Seed new profile's [mappings] and mirror tree from an existing host profile")
    init_p.add_argument("--interactive", "-i", action="store_true", help="Interactive hostname builder")
    init_p.set_defaults(map=None)

    # push (repo -> host)
    push_p = subparsers.add_parser("push", help="Push all configurations from the repository to the host")
    push_p.add_argument("--map", help="Override the default mapping file")
    push_p.add_argument("--host", help="Target host profile name (hosts/<NAME>/configs_map.cfg)")
    push_p.set_defaults(map=None)

    # pull (host -> repo)
    pull_p = subparsers.add_parser("pull", help="Pull drift from tracked host files into the repository mirror")
    pull_p.add_argument("--map", help="Override the default mapping file")
    pull_p.add_argument("--host", help="Target host profile name (hosts/<NAME>/configs_map.cfg)")
    pull_p.add_argument("--dry-run", action="store_true", help="Report drift without modifying repository files")
    pull_p.set_defaults(map=None)

    # add
    add_p = subparsers.add_parser("add", help="Add a local file to the repository and track it")
    add_p.add_argument("target", help="Path to the local file/dir to add")
    add_p.add_argument("--map", help="Override the default mapping file")
    add_p.add_argument("--host", help="Target host profile name (hosts/<NAME>/configs_map.cfg)")
    add_p.set_defaults(map=None)

    # status
    status_p = subparsers.add_parser("status", help="Show status of all tracked files")
    status_p.add_argument("--map", help="Override the default mapping file")
    status_p.add_argument("--host", help="Target host profile name (hosts/<NAME>/configs_map.cfg)")
    status_p.set_defaults(map=None)

    # forget
    forget_p = subparsers.add_parser("forget", help="Stop managing a file and restore it")
    forget_p.add_argument("target", help="Path to the tracked file")
    forget_p.add_argument("--map", help="Override the default mapping file")
    forget_p.add_argument("--host", help="Target host profile name (hosts/<NAME>/configs_map.cfg)")
    forget_p.add_argument("--all", action="store_true", help="Forget all tracked files (unlink-all)")
    forget_p.set_defaults(map=None)

    # edit
    edit_p = subparsers.add_parser("edit", help="Edit the repository version of a managed file")
    edit_p.add_argument("target", help="Path to the managed file")
    edit_p.add_argument("--map", help="Override the default mapping file")
    edit_p.add_argument("--host", help="Target host profile name (hosts/<NAME>/configs_map.cfg)")
    edit_p.set_defaults(map=None)

    # diff
    diff_p = subparsers.add_parser("diff", help="Show differences between repository and host")
    diff_p.add_argument("target", nargs="?", help="Specific file to diff (optional)")
    diff_p.add_argument("--map", help="Override the default mapping file")
    diff_p.add_argument("--host", help="Target host profile name (hosts/<NAME>/configs_map.cfg)")
    diff_p.set_defaults(map=None)

    # link (explicit)
    link_p = subparsers.add_parser("link", help="Link a specific repository path to a target path")
    link_p.add_argument("repo", help="Path in the repository")
    link_p.add_argument("target", help="Path in the home directory")
    link_p.add_argument("--map", help="Override the default mapping file")
    link_p.add_argument("--host", help="Target host profile name (hosts/<NAME>/configs_map.cfg)")
    link_p.set_defaults(map=None)

    # update
    update_p = subparsers.add_parser("update", help="Pull latest changes and run push")
    update_p.add_argument("--map", help="Override the default mapping file")
    update_p.add_argument("--host", help="Target host profile name (hosts/<NAME>/configs_map.cfg)")
    update_p.set_defaults(map=None)

    # mkarch
    mkarch_p = subparsers.add_parser("mkarch", help="Build customized Arch Linux ISO")
    mkarch_p.add_argument("usb", help="USB device to deploy to")
    mkarch_p.add_argument("--map", help="Override the default mapping file")
    mkarch_p.add_argument("--host", help="Target host profile name (labels the ISO hostname)")
    mkarch_p.set_defaults(map=None)

    # build
    build_p = subparsers.add_parser("build", help="Build PKGBUILD packages under pkgs/ into the local stones repo")
    build_p.add_argument("name", nargs="?", help="Package directory name under pkgs/")
    build_p.add_argument("--all", action="store_true", help="Build all packages under pkgs/")
    build_p.set_defaults(map=None)

    args = parser.parse_args()

    if args.cmd is None:
        parser.print_help()
        sys.exit(1)

    # Dispatch
    try:
        if args.cmd == "init":
            handle_init(args)
        elif args.cmd == "push":
            handle_push(args)
        elif args.cmd == "pull":
            handle_pull(args)
        elif args.cmd == "add":
            handle_add(args)
        elif args.cmd == "status":
            handle_status(args)
        elif args.cmd == "forget":
            handle_forget(args)
        elif args.cmd == "edit":
            handle_edit(args)
        elif args.cmd == "diff":
            handle_diff(args)
        elif args.cmd == "link":
            handle_link(args)
        elif args.cmd == "update":
            handle_update(args)
        elif args.cmd == "mkarch":
            handle_mkarch(args)
        elif args.cmd == "build":
            handle_build(args)
        else:
            print("❌ Unknown command: " + args.cmd)
            sys.exit(1)
    except KeyboardInterrupt:
        print("\n❌ Execution interrupted by user request.")
        sys.exit(130)
    except Exception as e:  # noqa: BLE001
        print("❌ Unhandled error: " + str(e))
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
