FROM node:22-alpine AS build
WORKDIR /app
RUN npm install react@18.3.1 react-dom@18.3.1 vite@6.4.1
COPY index.html main.jsx ./
RUN npx vite build
FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
COPY default.conf /etc/nginx/conf.d/default.conf
