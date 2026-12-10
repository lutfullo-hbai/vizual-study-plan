import type { Meta, StoryObj } from "@storybook/react";
import { NextIntlClientProvider } from "next-intl";
import type { SceneDocument } from "@/lib/scenes/types";
import { ScenePlayer } from "./scene-player";
import uzMessages from "../../messages/uz.json";

const scene: SceneDocument = {
  id: "variable-scene",
  actors: [{ id: "quti", type: "box", label: "Quti" }],
  steps: [
    { caption: "Bo‘sh quti turadi.", do: [{ type: "show", actor: "quti" }] },
    {
      caption: "Qutiga 5 soni tushadi.",
      do: [{ type: "set", actor: "quti", value: 5 }],
    },
    {
      caption: "Quti 5 sonini eslab qoladi.",
      do: [{ type: "keep", actor: "quti" }],
    },
  ],
  controls: [
    {
      type: "predict",
      question: "Qutida qanday qiymat qoladi?",
      options: ["5", "42"],
      answer: "5",
    },
    { type: "slider", label: "Tezlik", min: 0, max: 10, step: 1, default: 5 },
  ],
};

const meta: Meta<typeof ScenePlayer> = {
  title: "UI/ScenePlayer",
  component: ScenePlayer,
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
  args: { scene },
};

export default meta;
type Story = StoryObj<typeof ScenePlayer>;

export const Default: Story = {};
