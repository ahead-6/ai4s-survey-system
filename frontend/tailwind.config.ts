import type { Config } from "tailwindcss";

// 三栏工作台设计令牌：左栏深色导航 / 中栏白色对话 / 右栏浅灰产物。
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        rail: {
          900: "#0b1220",
          800: "#111a2e",
          700: "#1a2540",
        },
        panel: {
          left: "#0b1220",
          center: "#ffffff",
          right: "#f6f7f9",
        },
        accent: {
          DEFAULT: "#2563eb",
          soft: "#dbeafe",
        },
      },
      fontFamily: {
        sans: ["Inter", "Noto Sans SC", "system-ui", "-apple-system", "Segoe UI", "sans-serif"],
        mono: ["JetBrains Mono", "SFMono-Regular", "Consolas", "ui-monospace", "monospace"],
      },
      boxShadow: {
        card: "0 1px 2px rgba(15, 23, 42, 0.06), 0 1px 3px rgba(15, 23, 42, 0.04)",
      },
      keyframes: {
        "fade-up": {
          "0%": { opacity: "0", transform: "translateY(4px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
      },
      animation: {
        "fade-up": "fade-up 160ms ease-out",
      },
    },
  },
  plugins: [],
} satisfies Config;
