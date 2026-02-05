# Mistaber Dashboard Frontend
# Multi-stage: Node build → Nginx serve + reverse proxy

# Stage 1: Build
FROM node:20-alpine AS build
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
# In Docker, nginx proxies /graphql to backend — use relative URL
ENV VITE_GRAPHQL_URL=/graphql
ENV VITE_GRAPHQL_ENDPOINT=/graphql
ARG VITE_RECAPTCHA_SITE_KEY
ENV VITE_RECAPTCHA_SITE_KEY=${VITE_RECAPTCHA_SITE_KEY}
# Skip tsc type-checking (run separately in CI); just build with vite
RUN npx vite build

# Stage 2: Serve
FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
