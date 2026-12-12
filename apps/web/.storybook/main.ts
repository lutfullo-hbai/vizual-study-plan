import { fileURLToPath } from "node:url";
import type { StorybookConfig } from "@storybook/react-vite";

const config: StorybookConfig = {
  stories: ["../src/**/*.stories.@(ts|tsx)"],
  addons: ["@storybook/addon-essentials", "@storybook/addon-links"],
  framework: {
    name: "@storybook/react-vite",
    options: {},
  },
  docs: {
    autodocs: "tag",
  },
  viteFinal: async (config) => {
    config.esbuild = { ...config.esbuild, jsx: "automatic" };
    const srcDir = fileURLToPath(new URL("../src", import.meta.url));
    if (Array.isArray(config.resolve?.alias)) {
      config.resolve.alias.push({ find: "@", replacement: srcDir });
    } else {
      config.resolve = {
        ...config.resolve,
        alias: { ...(config.resolve?.alias ?? {}), "@": srcDir },
      };
    }
    return config;
  },
};

export default config;
