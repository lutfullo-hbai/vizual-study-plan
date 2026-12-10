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

const flowScene: SceneDocument = {
  id: "flow-scene",
  actors: [
    { id: "kirish", type: "flow", label: "Kirish" },
    { id: "tahlil", type: "flow", label: "Tahlil" },
    { id: "natija", type: "flow", label: "Natija" },
  ],
  steps: [
    {
      caption: "Birinchi tugun paydo bo‘ladi.",
      do: [{ type: "show", actor: "kirish" }],
    },
    {
      caption: "Ikkinchi tugun ulanadi.",
      do: [{ type: "show", actor: "tahlil" }],
    },
    {
      caption: "Uchinchi tugun ulanadi.",
      do: [{ type: "show", actor: "natija" }],
    },
    {
      caption: "Natija tayyor bo‘ladi.",
      do: [{ type: "set", actor: "natija", value: "Tayyor" }],
    },
  ],
  controls: [
    {
      type: "predict",
      question: "Oxirgi tugunda nima chiqadi?",
      options: ["Tayyor", "Bo‘sh"],
      answer: "Tayyor",
    },
  ],
};

export const Flow: Story = {
  args: { scene: flowScene },
};

const treeScene: SceneDocument = {
  id: "tree-scene",
  actors: [
    { id: "root", type: "tree", label: "Birinchi commit" },
    { id: "tahrir-a", type: "tree", label: "Tahrir: sarlavha", parent: "root" },
    { id: "tahrir-b", type: "tree", label: "Tahrir: matn", parent: "root" },
    {
      id: "sarlavha",
      type: "tree",
      label: "Sarlavha tayyor",
      parent: "tahrir-a",
    },
  ],
  steps: [
    { caption: "Ildiz commit chiqadi.", do: [{ type: "show", actor: "root" }] },
    {
      caption: "Sarlavha tahriri ulanadi.",
      do: [{ type: "show", actor: "tahrir-a" }],
    },
    {
      caption: "Matn tahriri ulanadi.",
      do: [{ type: "show", actor: "tahrir-b" }],
    },
    {
      caption: "Sarlavha tuguni chiqadi.",
      do: [{ type: "show", actor: "sarlavha" }],
    },
    {
      caption: "Sarlavha tayyor bo‘ladi.",
      do: [{ type: "set", actor: "sarlavha", value: "Tayyor" }],
    },
  ],
  controls: [
    {
      type: "predict",
      question: "Sarlavha tugunida nima chiqadi?",
      options: ["Tayyor", "Bo‘sh"],
      answer: "Tayyor",
    },
  ],
};

export const Tree: Story = {
  args: { scene: treeScene },
};
