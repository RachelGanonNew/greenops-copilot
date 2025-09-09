// API Configuration
export const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

// Authentication Configuration
export const AUTH_CONFIG = {
  // Descope configuration will be added here
  descope: {
    projectId: process.env.NEXT_PUBLIC_DESCOPE_PROJECT_ID || '',
    baseUrl: process.env.NEXT_PUBLIC_DESCOPE_BASE_URL || 'https://api.descope.com',
    sessionTokenViaCookie: true,
  },
  // Session configuration
  session: {
    sessionTokenName: 'ds',
    refreshTokenName: 'rt',
    sessionTokenPath: '/',
    refreshTokenPath: '/',
    signInPath: '/auth/sign-in',
    signUpPath: '/auth/sign-up',
    homePath: '/dashboard',
  },
};

// Application Constants
export const APP_CONSTANTS = {
  appName: 'EcoCommit',
  appDescription: 'Track and reduce your carbon footprint with every purchase',
  defaultCurrency: 'USD',
  defaultCarbonUnit: 'kg CO₂e',
  carbonIntensity: {
    // Average carbon intensity factors (kg CO2e per $ spent)
    groceries: 0.2,
    shopping: 0.8,
    transport: 1.2,
    utilities: 0.5,
    other: 0.3,
  },
  // Sustainable alternatives data sources
  sustainableAlternatives: {
    openFoodFacts: {
      baseUrl: 'https://world.openfoodfacts.org',
    },
    openProductData: {
      baseUrl: 'https://world.openproductdata.org',
    },
  },
};

// Feature Flags
export const FEATURE_FLAGS = {
  enableEmailReceipts: process.env.NEXT_PUBLIC_FEATURE_EMAIL_RECEIPTS === 'true',
  enableBankSync: process.env.NEXT_PUBLIC_FEATURE_BANK_SYNC === 'true',
  enableProductScanning: process.env.NEXT_PUBLIC_FEATURE_PRODUCT_SCANNING === 'true',
  enableSocialSharing: process.env.NEXT_PUBLIC_FEATURE_SOCIAL_SHARING === 'true',
};

// UI Configuration
export const UI_CONFIG = {
  theme: {
    defaultTheme: 'system',
    themes: ['light', 'dark', 'system'],
  },
  pagination: {
    defaultPageSize: 10,
    pageSizes: [5, 10, 25, 50],
  },
  dateFormat: 'MMM d, yyyy',
  dateTimeFormat: 'MMM d, yyyy h:mm a',
};

// API Endpoints
export const API_ENDPOINTS = {
  auth: {
    login: `${API_BASE_URL}/auth/login`,
    register: `${API_BASE_URL}/auth/register`,
    logout: `${API_BASE_URL}/auth/logout`,
    me: `${API_BASE_URL}/auth/me`,
  },
  transactions: {
    base: `${API_BASE_URL}/transactions`,
    byId: (id: string) => `${API_BASE_URL}/transactions/${id}`,
    byUser: (userId: string) => `${API_BASE_URL}/users/${userId}/transactions`,
    uploadReceipt: `${API_BASE_URL}/transactions/upload-receipt`,
  },
  carbonFootprint: {
    base: `${API_BASE_URL}/carbon-footprint`,
    byUser: (userId: string) => `${API_BASE_URL}/users/${userId}/carbon-footprint`,
    history: (userId: string) => `${API_BASE_URL}/users/${userId}/carbon-footprint/history`,
  },
  sustainableProducts: {
    base: `${API_BASE_URL}/sustainable-products`,
    search: `${API_BASE_URL}/sustainable-products/search`,
    byCategory: (category: string) => `${API_BASE_URL}/sustainable-products/category/${category}`,
  },
  users: {
    base: `${API_BASE_URL}/users`,
    byId: (id: string) => `${API_BASE_URL}/users/${id}`,
    preferences: (userId: string) => `${API_BASE_URL}/users/${userId}/preferences`,
    goals: (userId: string) => `${API_BASE_URL}/users/${userId}/goals`,
  },
};

// Validation Schemas
export const VALIDATION_SCHEMAS = {
  email: /^[^\s@]+@[^\s@]+\.[^\s@]+$/,
  password: /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]{8,}$/,
  url: /^(https?:\/\/)?([\w-]+\.)+[\w-]+(\/[\w- .\/?%&=]*)?$/,
};

// Error Messages
export const ERROR_MESSAGES = {
  required: 'This field is required',
  invalidEmail: 'Please enter a valid email address',
  invalidPassword: 'Password must be at least 8 characters long and contain at least one uppercase letter, one lowercase letter, one number, and one special character',
  passwordsDontMatch: 'Passwords do not match',
  somethingWentWrong: 'Something went wrong. Please try again later.',
  networkError: 'Network error. Please check your connection and try again.',
  unauthorized: 'You are not authorized to perform this action',
  notFound: 'The requested resource was not found',
  serverError: 'An error occurred on the server. Please try again later.',
};

export default {
  API_BASE_URL,
  AUTH_CONFIG,
  APP_CONSTANTS,
  FEATURE_FLAGS,
  UI_CONFIG,
  API_ENDPOINTS,
  VALIDATION_SCHEMAS,
  ERROR_MESSAGES,
};
