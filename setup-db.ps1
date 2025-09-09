# Setup database and environment
$env:DATABASE_URL="postgresql://postgres:postgres@localhost:5432/ecocommit?schema=public"
$env:NEXTAUTH_URL="http://localhost:3000"
$env:NEXTAUTH_SECRET=[Convert]::ToBase64String([Security.Cryptography.RandomNumberGenerator]::GetBytes(32))

# Create .env file
@"
# Database
DATABASE_URL="$env:DATABASE_URL"

# NextAuth
NEXTAUTH_URL="$env:NEXTAUTH_URL"
NEXTAUTH_SECRET="$env:NEXTAUTH_SECRET"

# OAuth (optional)
GOOGLE_CLIENT_ID=""
GOOGLE_CLIENT_SECRET=""
GITHUB_CLIENT_ID=""
GITHUB_CLIENT_SECRET=""
"@ | Out-File -FilePath .env -Encoding utf8

Write-Host "✅ Environment file created" -ForegroundColor Green

# Run Prisma commands
Write-Host "🚀 Setting up database..." -ForegroundColor Cyan
npx prisma generate
npx prisma migrate dev --name init

Write-Host "✨ Database setup complete!" -ForegroundColor Green
