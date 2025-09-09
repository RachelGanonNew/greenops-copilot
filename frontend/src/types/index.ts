import { Icons } from '@/components/icons';

// Transaction types
export interface Transaction {
  id: string;
  user_id: string;
  amount: number;
  merchant: string;
  category: string;
  date: string;
  created_at: string;
  updated_at: string;
  carbon_impact_kg?: number;
  description?: string;
}

// Carbon footprint types
export interface CarbonFootprint {
  id: string;
  user_id: string;
  date: string;
  total_kg: number;
  by_category: Record<string, number>;
  highest_impact_category?: string;
  reduction_tips?: string[];
  savings_opportunities?: SavingsOpportunity[];
}

// Savings opportunity type
export interface SavingsOpportunity {
  id?: string;
  category: string;
  title: string;
  description: string;
  potential_savings_kg: number;
  difficulty: 'easy' | 'medium' | 'hard';
  category_spend: number;
  is_completed?: boolean;
  created_at?: string;
  updated_at?: string;
}

// User types
export interface User {
  id: string;
  email: string;
  name?: string;
  created_at: string;
  updated_at: string;
}

// API response types
export interface ApiResponse<T> {
  data?: T;
  error?: string;
  message?: string;
}

// Chart data type
export interface ChartDataItem {
  name: string;
  value: number;
}

// Recommendation type
export interface Recommendation {
  id: string;
  title: string;
  impact: string;
  action: string;
  icon: keyof typeof Icons;
}

// Category type
export interface Category {
  name: string;
  amount: number;
  percentage: number;
}

// Transaction category enum
export enum TransactionCategory {
  GROCERIES = 'groceries',
  DINING = 'dining',
  COFFEE = 'coffee',
  CLOTHING = 'clothing',
  ELECTRONICS = 'electronics',
  HOME = 'home',
  BEAUTY = 'beauty',
  PUBLIC_TRANSPORT = 'public_transport',
  RIDE_SHARE = 'ride_share',
  CAR_RENTAL = 'car_rental',
  FLIGHTS = 'flights',
  UTILITIES = 'utilities',
  RENEWABLES = 'renewables',
  ENTERTAINMENT = 'entertainment',
}

// AI Agent types
export interface AgentAction {
  action_type: string;
  title: string;
  description: string;
  priority: 'low' | 'medium' | 'high';
  metadata?: Record<string, any>;
  id?: string;
  created_at?: string;
  updated_at?: string;
}

export interface AISummary {
  current_footprint_kg: number;
  change_percent: number;
  change_direction: 'up' | 'down' | 'neutral';
  top_category: string;
  suggested_actions: AgentAction[];
}

// Extended NextAuth types
declare module 'next-auth' {
  interface Session {
    user: User & { id: string };
  }
}

declare module 'next-auth/jwt' {
  interface JWT {
    id: string;
  }
}
