FROM node:22-bookworm-slim AS dependencies

WORKDIR /app
RUN chown node:node /app
USER node
ENV NEXT_TELEMETRY_DISABLED=1

COPY --chown=node:node package.json package-lock.json ./
RUN npm ci --no-audit --no-fund

FROM dependencies AS e2e
USER root
RUN ./node_modules/.bin/playwright install-deps chromium
USER node
RUN ./node_modules/.bin/playwright install --only-shell chromium
COPY --chown=node:node playwright.config.ts ./
COPY --chown=node:node tests ./tests
CMD ["npm", "run", "test:e2e"]

FROM dependencies AS development
COPY --chown=node:node . .
EXPOSE 3000
CMD ["npm", "run", "dev", "--", "--hostname", "0.0.0.0"]
