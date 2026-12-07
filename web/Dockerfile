FROM node:24-alpine

WORKDIR /app
ENV NEXT_TELEMETRY_DISABLED=1

COPY package.json package-lock.json ./
RUN npm ci --no-audit --no-fund \
    && sha1sum package-lock.json > node_modules/.lock-hash

COPY . .

EXPOSE 3000
# docker-entrypoint.sh: package-lock.json değiştiyse bağımlılıkları yeniden kurar.
CMD ["sh", "./docker-entrypoint.sh"]
