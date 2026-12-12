"use client";

import { useRef, useState, type FormEvent } from "react";
import { useTranslations } from "next-intl";
import { useQueryClient } from "@tanstack/react-query";
import { useTutorConversation } from "@/hooks/use-tutor";
import { createTutorConversation, streamTutorMessage } from "@/lib/api/tutor";
import { ApiError } from "@/lib/api/client";
import { Mascot } from "@/components/mascot/mascot";
import { Link } from "@/i18n/navigation";
import { Button } from "@/components/ui/button";

export function TutorPanel({
  trackSlug,
  moduleSlug,
  lessonSlug,
}: {
  trackSlug: string;
  moduleSlug: string;
  lessonSlug: string;
}) {
  const t = useTranslations("Tutor");
  const queryClient = useQueryClient();
  const [conversationId, setConversationId] = useState<string | null>(null);
  const { data: detail } = useTutorConversation(conversationId);
  const [draft, setDraft] = useState("");
  const [streamedText, setStreamedText] = useState("");
  const [sending, setSending] = useState(false);
  const [guest, setGuest] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const listRef = useRef<HTMLDivElement>(null);

  async function send(content: string) {
    const trimmed = content.trim();
    if (!trimmed || sending) {
      return;
    }
    setError(null);
    setSending(true);
    setStreamedText("");
    try {
      let activeId = conversationId;
      if (!activeId) {
        const created = await createTutorConversation(
          trackSlug,
          moduleSlug,
          lessonSlug,
        );
        activeId = created.id;
        setConversationId(activeId);
      }
      await streamTutorMessage(activeId, trimmed, (text) => {
        setStreamedText(text);
      });
      await queryClient.invalidateQueries({
        queryKey: ["tutor-conversation", activeId],
      });
      setStreamedText("");
      setDraft("");
    } catch (caught) {
      if (caught instanceof ApiError && caught.status === 401) {
        setGuest(true);
      } else {
        setError(
          caught instanceof ApiError ? caught.detail : t("genericError"),
        );
      }
    } finally {
      setSending(false);
    }
  }

  function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    void send(draft);
  }

  const messages = detail?.messages ?? [];
  const userMessageCount = messages.filter(
    (message) => message.role === "user",
  ).length;

  return (
    <section className="lesson-block tutor-panel" aria-label={t("title")}>
      <div className="tutor-header">
        <Mascot mood={sending ? "thinking" : "idle"} size={56} />
        <div>
          <h2>{t("title")}</h2>
          <p className="tutor-welcome">{t("welcome")}</p>
          {userMessageCount > 0 ? (
            <p className="tutor-level">
              {t("hintLevel", { level: Math.min(3, userMessageCount + 1) })}
            </p>
          ) : null}
        </div>
      </div>

      {guest ? (
        <p role="status">
          {t("signInRequired")} <Link href="/login">{t("signIn")}</Link>
        </p>
      ) : (
        <>
          <div className="tutor-messages" ref={listRef} aria-live="polite">
            {messages.map((message) => (
              <p
                key={message.id}
                className={`tutor-message tutor-message-${message.role}`}
              >
                {message.content}
              </p>
            ))}
            {streamedText ? (
              <p className="tutor-message tutor-message-assistant">
                {streamedText}
              </p>
            ) : null}
            {sending && !streamedText ? (
              <p className="tutor-typing">{t("typing")}</p>
            ) : null}
          </div>

          <div className="tutor-quick-actions">
            <Button
              type="button"
              variant="secondary"
              size="sm"
              disabled={sending}
              onClick={() => void send(t("explainSimplerPrompt"))}
            >
              {t("explainSimpler")}
            </Button>
            <Button
              type="button"
              variant="secondary"
              size="sm"
              disabled={sending}
              onClick={() => void send(t("giveExamplePrompt"))}
            >
              {t("giveExample")}
            </Button>
          </div>

          <form className="tutor-form" onSubmit={onSubmit}>
            <label htmlFor="tutor-input">{t("title")}</label>
            <div className="tutor-input-row">
              <input
                id="tutor-input"
                type="text"
                value={draft}
                placeholder={t("placeholder")}
                maxLength={4000}
                onChange={(event) => setDraft(event.target.value)}
              />
              <Button type="submit" disabled={sending || draft.trim() === ""}>
                {t("send")}
              </Button>
            </div>
          </form>
          {error ? (
            <p className="form-error" role="alert">
              {error}
            </p>
          ) : null}
        </>
      )}
    </section>
  );
}
