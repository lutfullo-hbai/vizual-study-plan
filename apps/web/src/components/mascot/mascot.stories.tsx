import type { Meta, StoryObj } from "@storybook/react";
import { Mascot } from "./mascot";

const meta: Meta<typeof Mascot> = {
  title: "UI/Mascot",
  component: Mascot,
  tags: ["autodocs"],
  args: {
    mood: "idle",
  },
  argTypes: {
    mood: { control: "select", options: ["idle", "happy", "thinking"] },
  },
};

export default meta;
type Story = StoryObj<typeof Mascot>;

export const Default: Story = {};

export const States: Story = {
  render: () => (
    <div style={{ display: "flex", gap: 24, flexWrap: "wrap" }}>
      <Mascot mood="idle" message="Salom!" />
      <Mascot mood="happy" message="Zo‘r!" />
      <Mascot mood="thinking" message="Hmm…" />
    </div>
  ),
};
