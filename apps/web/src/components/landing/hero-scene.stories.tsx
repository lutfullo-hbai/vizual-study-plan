import type { Meta, StoryObj } from "@storybook/react";
import { NextIntlClientProvider } from "next-intl";
import { HeroScene } from "./hero-scene";
import uzMessages from "../../messages/uz.json";

const meta: Meta<typeof HeroScene> = {
  title: "UI/HeroScene",
  component: HeroScene,
  tags: ["autodocs"],
  decorators: [
    (Story) => (
      <NextIntlClientProvider locale="uz" messages={uzMessages}>
        <div style={{ maxWidth: 420 }}>
          <Story />
        </div>
      </NextIntlClientProvider>
    ),
  ],
};

export default meta;
type Story = StoryObj<typeof HeroScene>;

export const Default: Story = {};
