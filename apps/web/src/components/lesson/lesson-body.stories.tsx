import { useEffect, useState } from "react";
import type { Meta, StoryObj } from "@storybook/react";
import { NextIntlClientProvider } from "next-intl";
import { serialize } from "next-mdx-remote/serialize";
import type { MDXRemoteSerializeResult } from "next-mdx-remote";
import { LessonBody } from "./lesson-body";
import { QueryProvider } from "../providers/query-provider";
import type { SceneDocument } from "@/lib/scenes/types";
import uzMessages from "../../messages/uz.json";

const MDX_SOURCE = `<Hook>
Sizningcha, telefon raqamingiz qayerda saqlanadi?
</Hook>

<Scene id="variable-scene" />
<Practice id="variable-practice" />
<Recall />

<GlossaryTip term="ozgaruvchi">O'zgaruvchi</GlossaryTip> — qiymat saqlaydigan nomli quti.`;

const scene: SceneDocument = {
  id: "variable-scene",
  actors: [{ id: "quti", type: "box", label: "Quti" }],
  steps: [
    { caption: "Bo‘sh quti turadi.", do: [{ type: "show", actor: "quti" }] },
    {
      caption: "Qutiga 5 tushadi.",
      do: [{ type: "set", actor: "quti", value: 5 }],
    },
  ],
  controls: [
    {
      type: "predict",
      question: "Qanday qiymat qoladi?",
      options: ["5", "42"],
    },
  ],
};

function LessonBodyStory() {
  const [serialized, setSerialized] = useState<MDXRemoteSerializeResult | null>(
    null,
  );

  useEffect(() => {
    let cancelled = false;
    serialize(MDX_SOURCE).then((result) => {
      if (!cancelled) {
        setSerialized(result);
      }
    });
    return () => {
      cancelled = true;
    };
  }, []);

  if (!serialized) {
    return <p>Yuklanmoqda…</p>;
  }
  return <LessonBody serialized={serialized} scene={scene} />;
}

const meta: Meta<typeof LessonBodyStory> = {
  title: "UI/LessonBody",
  component: LessonBodyStory,
  tags: ["autodocs"],
  decorators: [
    (Story) => (
      <QueryProvider>
        <NextIntlClientProvider locale="uz" messages={uzMessages}>
          <div style={{ maxWidth: 640 }}>
            <Story />
          </div>
        </NextIntlClientProvider>
      </QueryProvider>
    ),
  ],
};

export default meta;
type Story = StoryObj<typeof LessonBodyStory>;

export const Default: Story = {};
