// Minimal flat config so the global pre-commit hook can lint .ts/.js assets.
// The TypeScript parser is installed locally via package.json (no global installs).
import tsParser from "@typescript-eslint/parser";

export default [
    {
        files: ["**/*.ts", "**/*.js", "**/*.mjs"],
        languageOptions: {
            parser: tsParser,
            parserOptions: {
                ecmaVersion: "latest",
                sourceType: "module",
            },
            globals: {
                console: "readonly",
                process: "readonly",
                setTimeout: "readonly",
                clearTimeout: "readonly",
                setInterval: "readonly",
                clearInterval: "readonly",
                fetch: "readonly",
                AbortController: "readonly",
                TextEncoder: "readonly",
                TextDecoder: "readonly",
                structuredClone: "readonly",
            },
        },
        rules: {
            "no-unused-vars": "warn",
            "no-undef": "error",
        },
    },
    {
        ignores: ["**/node_modules/**"],
    },
];