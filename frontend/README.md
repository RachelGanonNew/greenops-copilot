# GreenOps Copilot - Frontend

GreenOps Copilot is a Next.js application that helps development teams optimize their GitHub repositories and CI/CD pipelines for cost and carbon efficiency by identifying inefficiencies and suggesting actionable improvements.

## Features

- **GitHub Integration**: Connect and analyze GitHub repositories
- **CI/CD Analysis**: Identify inefficiencies in your CI/CD pipelines
- **Cost Optimization**: Reduce cloud costs through intelligent recommendations
- **Carbon Footprint Analysis**: Calculate and visualize the environmental impact
- **Automated Fixes**: Generate pull requests with suggested improvements
- **Slack Integration**: Receive notifications and approve changes directly from Slack

## Tech Stack

- **Frontend**: Next.js 14 with TypeScript
- **Styling**: Tailwind CSS with shadcn/ui components
- **State Management**: React Query + Zustand
- **Form Handling**: React Hook Form with Zod validation
- **Authentication**: Descope
- **Data Visualization**: Recharts
- **API Client**: Axios with interceptors
- **GitHub Integration**: Octokit
- **CI/CD Analysis**: Custom rules engine

## Getting Started

### Prerequisites

- Node.js 18+ and npm/yarn/pnpm
- Environment variables (see `.env.example`)

### Installation

1. Clone the repository
2. Install dependencies:

```bash
npm install
# or
yarn install
# or
pnpm install
```

3. Copy the example environment file and update with your settings:

```bash
cp .env.example .env.local
```

4. Run the development server:

```bash
npm run dev
# or
yarn dev
# or
pnpm dev
```

5. Open [http://localhost:3000](http://localhost:3000) in your browser

## Project Structure

```
src/
├── app/                    # App router pages and layouts
├── components/             # Reusable UI components
├── hooks/                  # Custom React hooks
│   ├── use-auth.ts         # Authentication state and methods
│   ├── use-transactions.ts # Transaction management
│   ├── use-carbon-footprint.ts # Carbon footprint calculations
│   └── use-sustainable-products.ts # Product recommendations
├── lib/
│   ├── api/                # API client and services
│   │   ├── client.ts       # Axios instance with interceptors
│   │   ├── auth.ts         # Authentication API
│   │   ├── transactions.ts # Transactions API
│   │   └── carbon-footprint.ts # Carbon footprint API
│   └── validations/        # Zod validation schemas
└── types/                  # TypeScript type definitions
```

## API Services

### Authentication

```typescript
// Login
authService.login(credentials: { email: string, password: string });

// Register
authService.register(userData: { name: string, email: string, password: string });

// Logout
authService.logout();

// Get current user
authService.getCurrentUser();
```

### Transactions

```typescript
// Get transactions
transactionService.getTransactions(filters);

// Create transaction
transactionService.createTransaction(transactionData);

// Update transaction
transactionService.updateTransaction(id, updates);

// Delete transaction
transactionService.deleteTransaction(id);

// Upload receipt
transactionService.uploadReceipt(file);
```

### Carbon Footprint

```typescript
// Get carbon footprint
carbonFootprintService.getFootprint(userId, filters);

// Get footprint summary
carbonFootprintService.getFootprintSummary(userId, period);

// Calculate savings
carbonFootprintService.calculateSavings(originalItems, alternativeItems);
```

## Custom Hooks

### useAuth

```typescript
const {
  user,
  isAuthenticated,
  isLoading,
  login,
  register,
  logout
} = useAuth(requireAuth = false);
```

### useTransactions

```typescript
const {
  transactions,
  isLoading,
  error,
  createTransaction,
  updateTransaction,
  deleteTransaction,
  uploadReceipt
} = useTransactions(initialFilters);
```

### useCarbonFootprint

```typescript
const {
  footprint,
  summary,
  history,
  isLoading,
  fetchSummary,
  calculateSavings
} = useCarbonFootprint(userId, initialFilters);
```

## Validation Schemas

### Authentication

```typescript
// Login
const loginSchema = z.object({
  email: z.string().email(),
  password: z.string().min(8)
});

// Registration
const registerSchema = z.object({
  name: z.string().min(2),
  email: z.string().email(),
  password: z.string().min(8).regex(/[A-Za-z\d@$!%*?&]/)
});
```

### Transactions

```typescript
const transactionSchema = z.object({
  amount: z.number().positive(),
  currency: z.string().length(3),
  merchant: z.string().min(1),
  category: z.enum(['food', 'transportation', /* ... */]),
  date: z.string().or(z.date())
});
```

## Environment Variables

Create a `.env.local` file in the root directory with the following variables:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_DESCOPE_PROJECT_ID=your-descope-project-id
NEXT_PUBLIC_DESCOPE_BASE_URL=https://api.descope.com
```

## Development

- Run the development server: `npm run dev`
- Build for production: `npm run build`
- Start production server: `npm start`
- Run tests: `npm test`
- Lint code: `npm run lint`
- Format code: `npm run format`

## Deployment

This project is configured for deployment on Vercel. For other platforms, refer to the [Next.js deployment documentation](https://nextjs.org/docs/app/building-your-application/deploying).

## License

MIT
