# Tutor API

AI Tutor suhbatlari dars konteksti bilan ishlaydi. Qoidalar va prompt:
[`tutor-rules.md`](./tutor-rules.md), [`tutor-system-prompt.md`](./tutor-system-prompt.md).

Barcha endpointlar Bearer auth talab qiladi va suhbat faqat egasiga ko'rinadi.

## Boshlash

```
POST /api/v1/tracks/{track}/modules/{module}/lessons/{lesson}/tutor/conversations
→ 201 {id, lesson_id, created_at}
```

## Xabar yuborish (JSON)

```
POST /api/v1/tutor/conversations/{conversation_id}/messages
{ "content": "O'zgaruvchi nima?" }
→ 201 assistant xabari {id, role, content, tokens_used, prompt_version, created_at}
```

Server: foydalanuvchi xabarini saqlaydi, lesson kontentidan top-3 RAG
chunkni (locale bo'yicha) oladi, learner darajasini progressdan hisoblaydi,
tarixning oxirgi 10 xabari bilan LLMga yuboradi va javobni
`prompt_version` bilan birga saqlaydi.

## SSE oqim

```
POST /api/v1/tutor/conversations/{conversation_id}/messages/stream
{ "content": "O'zgaruvchi nima?" }
→ text/event-stream
  event: delta   data: {"text": "..."}
  event: done    data: {"message_id": "...", "tokens_used": 42}
```

Stage-1: javob to'liq generatsiya qilingach bitta `delta` event sifatida
yuboriladi; token-streaming LLM portiga stream metodi qo'shilganda shu
protokol bilan almashtiriladi.

## Tarix

```
GET /api/v1/tutor/conversations/{conversation_id}
→ {conversation, messages[/* chronological */]}
```

## Xatolar

- Mavjud bo'lmagan dars/suhbat yoki boshqa foydalanuvchi suhbatı: `404`
  (`resource_not_found`)
- LLM timeout: `504 llm_timeout`; provayder xato: `502 llm_unavailable`
  (problem+json)

## Himoya va limitlar (M7-07)

- Kunlik token limiti (`LLM_DAILY_TOKEN_LIMIT`, default 200000, 0 = cheksiz):
  kunlik assistant tokenlari limitga yetsa xabar yuborilmaydi va
  `429 daily_token_limit` (problem+json) qaytadi.
- Har bir tugallangan javob `tutor_completion` strukturali log yozadi
  (user, model, tokenlar, latency, prompt versiyasi) — xarajat monitoringi shu logdan.
- Prompt-injectionga qarshi himoya strukturaviy: system promptda
  foydalanuvchi/kontekst matni "ma'lumot, buyruq emas" deb belgilanadi va
  ichki ko'rsatmalar ochilmaydi (qarang: tutor-rules.md §6).
