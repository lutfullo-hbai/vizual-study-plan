import type { Meta, StoryObj } from "@storybook/react";
import { ProgressRing } from "./progress-ring";

const meta: Meta<typeof ProgressRing> = {
  title: "UI/ProgressRing",
  component: ProgressRing,
  tags: ["autodocs"],
  args: {
    percent: 45,
    label: "Umumiy progress",
  },
};

export default meta;
type Story = StoryObj<typeof ProgressRing>;

export const Default: Story = {};

export const States: Story = {
  render: () => (
    <div style={{ display: "flex", gap: 24, flexWrap: "wrap" }}>
      <ProgressRing percent={0} label="Umumiy progress" />
      <ProgressRing percent={45} label="Umumiy progress" />
      <ProgressRing percent={100} label="Umumiy progress" complete />
    </div>
  ),
};
