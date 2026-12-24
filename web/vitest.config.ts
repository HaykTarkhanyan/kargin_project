import { configDefaults, defineConfig } from "vitest/config";
import react from "@vitejs/plugin-react";
import { fileURLToPath } from "node:url";

// Node 25+ has its own localStorage, undefined unless given a file, and it hides jsdom's.
// Older versions (CI) don't know the flag that turns it off.
const NODE_MAJOR = Number(process.versions.node.split(".")[0]);

export default defineConfig({
  plugins: [react()],
  test: {
    environment: "jsdom",
    globals: true,
    setupFiles: ["./vitest.setup.ts"],
    execArgv: NODE_MAJOR >= 25 ? ["--no-experimental-webstorage"] : [],
    // rules-tests need the Firestore emulator — they run via `npm run test:rules`.
    exclude: [...configDefaults.exclude, "rules-tests/**"],
  },
  resolve: { alias: { "@": fileURLToPath(new URL("./", import.meta.url)) } },
});
