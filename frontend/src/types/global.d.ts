// Type definitions for global objects and modules
declare module 'zod' {
  export * from 'zod/lib/types';
}

declare global {
  // Add global type declarations here
  interface Window {
    // Add any browser globals you need to access
    gtag?: (...args: any[]) => void;
  }
}

// This file ensures TypeScript treats .css and other asset imports correctly
declare module '*.module.css' {
  const classes: { [key: string]: string };
  export default classes;
}

declare module '*.svg' {
  import React = require('react');
  export const ReactComponent: React.FC<React.SVGProps<SVGSVGElement>>;
  const src: string;
  export default src;
}

declare module '*.png';
declare module '*.jpg';
declare module '*.jpeg';
declare module '*.gif';
declare module '*.webp';
