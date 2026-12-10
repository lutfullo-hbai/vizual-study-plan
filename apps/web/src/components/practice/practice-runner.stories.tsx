import type { Meta, StoryObj } from "@storybook/react";
import { NextIntlClientProvider } from "next-intl";
import { PracticeRunner } from "./practice-runner";
import uzMessages from "../../messages/uz.json";

const meta: Meta<typeof PracticeRunner> = {
  title: "UI/PracticeRunner",
  component: PracticeRunner,
  tags: ["autodocs"],
  decorators: [
    (Story) => (
      <NextIntlClientProvider locale="uz" messages={uzMessages}>
        <div style={{ maxWidth: 640 }}>
          <Story />
        </div>
      </NextIntlClientProvider>
    ),
  ],
  args: {
    starterCode: "print('salom')",
  },
};

export default meta;
type Story = StoryObj<typeof PracticeRunner>;

export const Default: Story = {};
