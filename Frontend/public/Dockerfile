# Vite + React dev container
FROM node:22-bookworm-slim

WORKDIR /app

# Install dependencies
COPY --chown=node:node package*.json ./
RUN npm ci

# Copy source
COPY --chown=node:node . .

# Ensure app files are owned by the non-root node user
# Ownership handled via --chown flags above; ensure write permissions for node
RUN chown -R node:node /app && chmod -R u+rwX /app
USER node

# Vite default port
EXPOSE 5173

# Run dev server accessible from outside the container
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0", "--port", "5173"]
