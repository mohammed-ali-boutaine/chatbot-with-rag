FROM node:20-alpine

# Install wget for healthcheck
RUN apk add --no-cache wget

WORKDIR /app

# Copy package files first for better caching
COPY package*.json ./

# Install dependencies (use npm ci for faster, more reliable installs)
RUN npm ci

# Copy application code
COPY . .

# Expose the port Vite will run on
EXPOSE 5173

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
  CMD wget --no-verbose --tries=1 --spider http://localhost:5173 || exit 1

# Run the development server with host flag
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]
