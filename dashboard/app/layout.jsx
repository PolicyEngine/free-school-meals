import "./globals.css";

export const metadata = {
  title: "Universal free school meals for primary pupils | PolicyEngine",
  description:
    "Interactive dashboard estimating the cost of making free school meals universal for all primary-school pupils in England, over true 2027 law, using PolicyEngine UK microsimulation.",
};

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
