/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: {
          950: "#0b0f14",
          900: "#10161d",
          800: "#18212b"
        },
        slateblue: {
          600: "#2b4c7e",
          500: "#35588c"
        },
        cyan: {
          400: "#3bb9cf",
          500: "#17a2b8"
        },
        amber: {
          500: "#f0b429"
        },
        emerald: {
          500: "#2fb67a"
        }
      },
      fontFamily: {
        display: ["Space Grotesk", "ui-sans-serif", "system-ui"],
        body: ["IBM Plex Sans", "ui-sans-serif", "system-ui"]
      },
      boxShadow: {
        card: "0 12px 30px rgba(8, 12, 18, 0.2)"
      }
    }
  },
  plugins: []
};
