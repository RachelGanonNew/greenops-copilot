'use client';

import { Button } from '@/components/ui/button';
import { Card, CardContent, CardFooter, CardHeader, CardTitle } from '@/components/ui/card';
import { Icons } from '@/components/icons';

type Product = {
  id: string;
  name: string;
  brand: string;
  category: string;
  price: number;
  carbon_footprint: number;
  image: string;
  rating: number;
  sustainability_score: number;
};

interface SustainableProductsProps {
  products: Product[];
  onViewAll?: () => void;
}

const ProductCard = ({ product }: { product: Product }) => {
  return (
    <div className="flex flex-col rounded-lg border p-4 hover:shadow-md transition-shadow">
      <div className="aspect-square overflow-hidden rounded-md bg-gray-100 mb-4">
        <img
          src={product.image || '/placeholder-product.jpg'}
          alt={product.name}
          className="h-full w-full object-cover"
        />
      </div>
      <div className="flex-1">
        <h3 className="font-medium">{product.name}</h3>
        <p className="text-sm text-muted-foreground">{product.brand}</p>
        
        <div className="mt-2 flex items-center justify-between">
          <span className="font-bold">${product.price.toFixed(2)}</span>
          <div className="flex items-center text-amber-500">
            <Icons.star className="h-4 w-4 fill-current" />
            <span className="ml-1 text-sm">{product.rating.toFixed(1)}</span>
          </div>
        </div>
        
        <div className="mt-2 flex items-center justify-between text-sm">
          <div className="flex items-center">
            <Icons.leaf className="h-4 w-4 text-green-500 mr-1" />
            <span>{(product.sustainability_score * 100).toFixed(0)}%</span>
          </div>
          <span className="text-muted-foreground">
            {product.carbon_footprint}kg CO₂e
          </span>
        </div>
      </div>
      <Button size="sm" className="mt-4 w-full">
        View Details
      </Button>
    </div>
  );
};

export function SustainableProducts({ products, onViewAll }: SustainableProductsProps) {
  if (products.length === 0) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Sustainable Products</CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-muted-foreground text-center py-8">
            No product recommendations available.
          </p>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card>
      <div className="flex items-center justify-between px-6 pt-6">
        <CardTitle className="text-lg">Sustainable Alternatives</CardTitle>
        {onViewAll && (
          <Button variant="ghost" size="sm" onClick={onViewAll}>
            View All
          </Button>
        )}
      </div>
      <CardContent className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 pt-6">
        {products.slice(0, 4).map((product) => (
          <ProductCard key={product.id} product={product} />
        ))}
      </CardContent>
    </Card>
  );
}
