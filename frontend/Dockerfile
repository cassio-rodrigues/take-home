FROM node:20-alpine AS build
WORKDIR /app
ARG NEXT_PUBLIC_BFF_URL=http://localhost:8000
ENV NEXT_PUBLIC_BFF_URL=${NEXT_PUBLIC_BFF_URL}

COPY package.json ./
RUN npm install

COPY . .
RUN npm run build

FROM node:20-alpine
WORKDIR /app
ARG NEXT_PUBLIC_BFF_URL=http://localhost:8000
ENV NEXT_PUBLIC_BFF_URL=${NEXT_PUBLIC_BFF_URL} \
    NODE_ENV=production

COPY --from=build /app/.next ./.next
COPY --from=build /app/node_modules ./node_modules
COPY --from=build /app/package.json ./package.json
COPY --from=build /app/next.config.js ./next.config.js
COPY --from=build /app/public ./public

EXPOSE 3000
CMD ["npm", "start"]
