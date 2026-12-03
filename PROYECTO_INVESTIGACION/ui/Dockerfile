# Frontend de INGENIUS — React + TypeScript + Vite
#
# Etapa 1: compila (tsc -b && vite build) → dist/
# Etapa 2: sirve dist/ con nginx en el puerto 5173
#
#   5173 NO es un capricho: es la Redirect URI registrada en Microsoft
#   Entra ID (http://localhost:5173). Si se sirve en otro puerto, el
#   inicio de sesión con Microsoft responde AADSTS500111.

#  Etapa de build
# node:24 = misma línea mayor que la usada en desarrollo (el package-lock
# está generado en Windows y no registra las dependencias opcionales por
# plataforma de Linux, así que `npm ci` lo reporta desincronizado y se usa
# `npm install`, que resuelve lo que haga falta para esta plataforma).
FROM node:24-alpine AS build
WORKDIR /app

# El binario de Electron no hace falta para `tsc -b && vite build`
ENV ELECTRON_SKIP_BINARY_DOWNLOAD=1

# Primero solo los manifiestos: el caché de npm sobrevive a cambios de src/
COPY ui/package.json ui/package-lock.json ./
RUN npm install --no-audit --no-fund

COPY ui/ ./
RUN npm run build

# Etapa de servir
FROM nginx:1.27-alpine

# SPA con fallback a index.html (la navegación es por estado, sin rutas
# de URL, pero se cubre igual por si se abre una ruta directa)
COPY ui/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html

EXPOSE 5173

HEALTHCHECK --interval=15s --timeout=5s --start-period=10s --retries=5 \
    CMD wget -qO- http://127.0.0.1:5173/ > /dev/null || exit 1

CMD ["nginx", "-g", "daemon off;"]
