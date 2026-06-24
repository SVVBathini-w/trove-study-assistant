/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#18212f",
        mist: "#f5f7fb",
      },
      boxShadow: {
        soft: "0 18px 45px rgba(24, 33, 47, 0.08)",
      },
    },
  },
  plugins: [],
};
