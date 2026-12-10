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

const graphScene: SceneDocument = {
  id: "graph-scene",
  actors: [
    { id: "in-1", type: "graph", label: "X1" },
    { id: "in-2", type: "graph", label: "X2" },
    { id: "h-1", type: "graph", label: "H1" },
    { id: "h-2", type: "graph", label: "H2" },
    { id: "h-3", type: "graph", label: "H3" },
    { id: "out", type: "graph", label: "Natija" },
  ],
  edges: [
    { from: "in-1", to: "h-1" },
    { from: "in-1", to: "h-2" },
    { from: "in-1", to: "h-3" },
    { from: "in-2", to: "h-1" },
    { from: "in-2", to: "h-2" },
    { from: "in-2", to: "h-3" },
    { from: "h-1", to: "out" },
    { from: "h-2", to: "out" },
    { from: "h-3", to: "out" },
  ],
  steps: [
    {
      caption: "Birinchi kirish chiqadi.",
      do: [{ type: "show", actor: "in-1" }],
    },
    {
      caption: "Ikkinchi kirish chiqadi.",
      do: [{ type: "show", actor: "in-2" }],
    },
    {
      caption: "Yashirin tugunlar chiqadi.",
      do: [{ type: "show", actor: "h-1" }],
    },
    {
      caption: "Yashirin tugunlar chiqadi.",
      do: [{ type: "show", actor: "h-2" }],
    },
    {
      caption: "Yashirin tugunlar chiqadi.",
      do: [{ type: "show", actor: "h-3" }],
    },
    {
      caption: "Chiqish tuguni chiqadi.",
      do: [{ type: "show", actor: "out" }],
    },
    {
      caption: "Natija tayyor bo‘ladi.",
      do: [{ type: "set", actor: "out", value: "Tayyor" }],
    },
  ],
  controls: [
    {
      type: "predict",
      question: "Chiqish tugunida nima chiqadi?",
      options: ["Tayyor", "Bo‘sh"],
      answer: "Tayyor",
    },
  ],
};

export const Graph: Story = {
  args: { scene: graphScene },
};

const plotScene: SceneDocument = {
  id: "plot-scene",
  actors: [{ id: "nuqta", type: "plot", label: "Hozirgi x" }],
  steps: [
    {
      caption: "Nuqta parabolada chiqadi.",
      do: [{ type: "show", actor: "nuqta" }],
    },
    {
      caption: "Nuqta chapdan boshlaydi.",
      do: [{ type: "set", actor: "nuqta", value: -4 }],
    },
    {
      caption: "Bir qadam minimum tomon.",
      do: [{ type: "set", actor: "nuqta", value: -1.5 }],
    },
    {
      caption: "Yana bir qadam.",
      do: [{ type: "set", actor: "nuqta", value: 0.5 }],
    },
    {
      caption: "Nuqta minimumga yetdi.",
      do: [{ type: "set", actor: "nuqta", value: 1 }],
    },
  ],
  controls: [
    {
      type: "predict",
      question: "Nuqta qayerda to‘xtaydi?",
      options: ["1", "-4"],
      answer: "1",
    },
    {
      type: "slider",
      label: "Minimum (a)",
      min: -3,
      max: 3,
      step: 0.5,
      default: 1,
    },
  ],
};

export const Plot: Story = {
  args: { scene: plotScene },
};

const memoryCodeScene: SceneDocument = {
  id: "memory-code-scene",
  actors: [
    {
      id: "kod",
      type: "code",
      label: "x = 2\ny = 3\nz = x + y\nprint(z)",
    },
    { id: "x", type: "memory", label: "x" },
    { id: "z", type: "memory", label: "z" },
  ],
  steps: [
    {
      caption: "Kod ekranda paydo bo‘ladi.",
      do: [{ type: "show", actor: "kod" }],
    },
    {
      caption: "Birinchi qator bajariladi: x ga 2 beriladi.",
      do: [{ type: "set", actor: "kod", value: 0 }],
    },
    {
      caption: "Xotirada x katagi chiqadi.",
      do: [{ type: "show", actor: "x" }],
    },
    {
      caption: "x ga 2 yoziladi.",
      do: [{ type: "set", actor: "x", value: 2 }],
    },
    {
      caption: "Uchinchi qator hisoblanadi.",
      do: [{ type: "set", actor: "kod", value: 2 }],
    },
    {
      caption: "Xotirada z katagi chiqadi.",
      do: [{ type: "show", actor: "z" }],
    },
    {
      caption: "z ga natija yoziladi.",
      do: [{ type: "set", actor: "z", value: 5 }],
    },
  ],
  controls: [
    {
      type: "predict",
      question: "z ning qiymati qanday?",
      options: ["5", "2"],
      answer: "5",
    },
  ],
};

export const MemoryCode: Story = {
  args: { scene: memoryCodeScene },
};

const tableScene: SceneDocument = {
  id: "table-scene",
  actors: [
    {
      id: "jadval",
      type: "table",
      label: "DataFrame\nIsm|Ball\nAli|90\nVali|75\nGuli|88",
    },
  ],
  steps: [
    { caption: "Jadval chiqadi.", do: [{ type: "show", actor: "jadval" }] },
    {
      caption: "Birinchi qator ajratiladi.",
      do: [{ type: "set", actor: "jadval", value: 0 }],
    },
    {
      caption: "Eng yuqori ballli qator ajratiladi.",
      do: [{ type: "set", actor: "jadval", value: 0 }],
    },
  ],
  controls: [
    {
      type: "predict",
      question: "Eng yuqori ball kimda?",
      options: ["Ali", "Vali"],
      answer: "Ali",
    },
  ],
};

export const Table: Story = {
  args: { scene: tableScene },
};

const embeddingScene: SceneDocument = {
  id: "embedding-scene",
  actors: [
    { id: "mushuk", type: "embedding", label: "mushuk" },
    { id: "it", type: "embedding", label: "it" },
    { id: "avto", type: "embedding", label: "avtomobil" },
  ],
  steps: [
    {
      caption: "Birinchi so‘z chiqadi.",
      do: [{ type: "show", actor: "mushuk" }],
    },
    {
      caption: "Mushuk joylashadi.",
      do: [{ type: "set", actor: "mushuk", value: "0.8,0.6" }],
    },
    { caption: "Ikkinchi so‘z chiqadi.", do: [{ type: "show", actor: "it" }] },
    {
      caption: "It mushukka yaqin joylashadi.",
      do: [{ type: "set", actor: "it", value: "0.6,0.4" }],
    },
    {
      caption: "Uchinchi so‘z chiqadi.",
      do: [{ type: "show", actor: "avto" }],
    },
    {
      caption: "Avtomobil uzoqroqda joylashadi.",
      do: [{ type: "set", actor: "avto", value: "-0.8,-0.5" }],
    },
  ],
  controls: [
    {
      type: "predict",
      question: "Qaysi so‘z mushukka eng yaqin?",
      options: ["it", "avtomobil"],
      answer: "it",
    },
  ],
};

export const Embedding: Story = {
  args: { scene: embeddingScene },
};

const terminalScene: SceneDocument = {
  id: "terminal-scene",
  actors: [
    {
      id: "term",
      type: "terminal",
      label: "docs/\ndocs/salom.txt = Salom, dunyo!\nreadme.txt = Boshlang",
    },
  ],
  steps: [
    { caption: "Terminal chiqadi.", do: [{ type: "show", actor: "term" }] },
    {
      caption: "cat buyrug‘i faylni ko‘rsatadi.",
      do: [{ type: "set", actor: "term", value: "Salom, dunyo!" }],
    },
  ],
  controls: [
    {
      type: "predict",
      question: "cat docs/salom.txt nima chiqaradi?",
      options: ["Salom, dunyo!", "Bo‘sh"],
      answer: "Salom, dunyo!",
    },
  ],
};

export const Terminal: Story = {
  args: { scene: terminalScene },
};
