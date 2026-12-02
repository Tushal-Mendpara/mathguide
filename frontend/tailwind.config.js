export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        paper: "#f3efe4",
        ink: "#1b2430",
        clay: "#c0562a",
        navy: "#24344d",
        card: "#fffdf8",
        line: "#e3d9c6",
        moss: "#2d6a4f",
        sand: "#e7dcc6",
      },
      fontFamily: {
        sans: ['"Avenir Next"', '"Segoe UI"', "sans-serif"],
        serif: ['"Iowan Old Style"', "Palatino", "Georgia", "serif"],
      },
      boxShadow: {
        desk: "0 1px 0 rgba(27,36,48,0.05), 0 12px 30px rgba(36,52,77,0.06)",
      },
    },
  },
  plugins: [],
};
