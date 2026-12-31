// Vercel function: GET /api/region, whether to ask before Google's tag runs (see api/_lib/region.ts).
// Relative imports need their .js extension (Vercel runs api/ as Node ESM).
import { handleRegion } from './_lib/region.js';

export function GET(req: Request) {
  return handleRegion(req);
}
