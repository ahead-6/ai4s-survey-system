import type { Config } from "tailwindcss";

// 设计令牌与三栏工作台布局相关的基础样式集中在 src/styles/index.css。
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        // 三栏工作台配色：左栏（导航）/ 中栏（对话）/ 右栏（产物）
        panel: {
          left: "#111827",
          center: "#ffffff",
          right: "#f9fafb",
        },
        accent: {
          DEFAULT: "#2563eb",
          soft: "#dbeafe",
        },
      },
      fontFamily: {
        sans: ["Inter", "Noto Sans SC", "system-ui", "sans-serif"],
        mono: ["JetBrains Mono", "ui-monospace", "monospace"],
      },
    },
  },
  plugins: [],
} satisfies Config;
