import { createCn } from "cn/config";

/**
 * Tailwind sınıflarını birleştirir (clsx + tailwind-merge). Figma yazı stilleri
 * (`text-h2`, `text-label-s` …, bkz. globals.css) yazı boyutu sayılır; böylece
 * `cn("text-sm", "text-h2")` yalnızca `text-h2` bırakır.
 */
export const cn = createCn({
  extend: {
    classGroups: {
      "font-size": [
        {
          text: [
            "display-xl",
            "display-l",
            "h1",
            "h2",
            "h3",
            "body-l",
            "body-m",
            "body-s",
            "label-m",
            "label-s",
            "overline",
            "reading",
            "reading-title",
            "numeric-l",
          ],
        },
      ],
    },
  },
});
