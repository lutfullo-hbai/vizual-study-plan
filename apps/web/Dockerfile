FROM node:22-alpine AS base
WORKDIR /app
RUN corepack enable && apk add --no-cache libc6-compat wget
ENV NEXT_TELEMETRY_DISABLED=1

FROM base AS dev
COPY package.json pnpm-lock.yaml* ./
RUN pnpm install || true
COPY . .
EXPOSE 3000
HEALTHCHECK --interval=10s --timeout=5s --retries=5 CMD wget -qO- http://localhost:3000/ || exit 1
CMD ["sh", "-c", "pnpm install && pnpm dev"]

FROM base AS build
COPY package.json pnpm-lock.yaml* ./
RUN pnpm install
COPY . .
RUN pnpm build

FROM base AS prod
ENV NODE_ENV=production
COPY --from=build /app/.next/standalone ./
COPY --from=build /app/.next/static ./.next/static
COPY --from=build /app/public ./public
EXPOSE 3000
HEALTHCHECK --interval=10s --timeout=5s --retries=5 CMD wget -qO- http://localhost:3000/ || exit 1
CMD ["node", "server.js"]
