FROM python:3.12-alpine AS build
WORKDIR /src
COPY apps.json build.py ./
COPY content ./content
RUN python build.py

FROM nginx:alpine
COPY --from=build /src/dist /usr/share/nginx/html
EXPOSE 80
