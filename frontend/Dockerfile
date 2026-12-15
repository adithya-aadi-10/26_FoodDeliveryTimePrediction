# Build the Vite/React SPA in a reproducible Node image.
FROM node:20-alpine AS frontend-builder
WORKDIR /ui
COPY frontend/package.json ./package.json
RUN npm install --no-audit --no-fund
COPY frontend/ ./
ARG VITE_API_URL=https://food-delivery-time-api-26.onrender.com
ENV VITE_API_URL=${VITE_API_URL}
RUN npm run build

# Serve static assets with a small, production-ready web server.
FROM nginx:1.27-alpine
COPY frontend/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=frontend-builder /ui/dist/ /usr/share/nginx/html/
EXPOSE 10000
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s CMD wget -q -O /dev/null http://127.0.0.1:10000/health || exit 1
CMD ["nginx", "-g", "daemon off;"]
