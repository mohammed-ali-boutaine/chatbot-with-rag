FROM node:20-alpine

WORKDIR /app

# Copy package files
COPY package.json package-lock.json* ./

# Install dependencies
RUN npm install

# Copy application code
COPY . .

# Expose the port Vite will run on
EXPOSE 5173

# Run the development server
CMD ["npm", "run", "dev", "--", "--host"]
