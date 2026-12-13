import type { NextConfig } from "next";
import createNextIntlPlugin from "next-intl/plugin";

// Tarayıcı her zaman aynı kökene (web) istek atar; /api/* ve /media/* istekleri FastAPI'ye yönlendirilir.
// Böylece httpOnly çerez sorunsuz çalışır ve CORS gerekmez.
const API_URL = process.env.API_URL ?? "http://localhost:8000";

// Geliştirme sunucusu, localhost dışındaki adreslerden (telefon, tünel) gelen sayfa dosyalarını
// engeller; o zaman düğmeler çalışmaz. Virgülle ayrılmış adresler: ALLOWED_DEV_ORIGINS=192.168.1.10,fluencify.smsekdev.com
const allowedDevOrigins = (process.env.ALLOWED_DEV_ORIGINS ?? "")
  .split(",")
  .map((o) => o.trim())
  .filter(Boolean);

const nextConfig: NextConfig = {
  allowedDevOrigins,
  // Docker'da ayrı klasör (.next-docker) kullanılır; yerelde çalışan `npm run build`
  // veya silinen `.next` klasörü konteynerdeki dev sunucusunu bozmasın diye.
  distDir: process.env.NEXT_DIST_DIR ?? ".next",
  cacheComponents: true,
  partialPrefetching: true,
  experimental: {
    // Next 16.5.1, (app) route group altındaki sayfalar için nedeni bulunamayan bir
    // "instant-unrendered-segment" uyarısı veriyor (yalnızca dev). Doğrulama şimdilik
    // sadece açıkça `export const instant` tanımlayan segmentlerle sınırlı. Bkz. P01 devir notları.
    instantInsights: { validationLevel: "manual-warning" },
  },
  turbopack: {
    rules: {
      "*.css": {
        loaders: ["@tailwindcss/turbopack"],
        as: "*.css",
      },
    },
  },
  async rewrites() {
    return [
      { source: "/api/:path*", destination: `${API_URL}/api/:path*` },
      // Ses, görsel ve grafikler (content/media, P03-T03)
      { source: "/media/:path*", destination: `${API_URL}/media/:path*` },
    ];
  },
};

const withNextIntl = createNextIntlPlugin("./src/i18n/request.ts");
export default withNextIntl(nextConfig);
