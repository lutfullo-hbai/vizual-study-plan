# ADR-0001: Modulli monolit

- Status: accepted
- Date: 2026-12-06

## Context

Jamoa kichik, domen tez o'zgaradi. MVP uchun tez yetkazish va sodda operatsiya kerak.

## Decision

Bitta repo va bitta backend ilovasi ichida aniq modul chegaralari bilan modulli monolit quriladi.
Chegaralar buzilmaydi; keyin kerak bo'lsa modullar alohida servisga ajratiladi.

## Consequences

- Yangi featurelar tezroq chiqadi.
- Deploy va debug soddaroq.
- Modul chegarasini buzish texnik qarzni oshiradi.
