import type { Metadata } from "next"; import "./globals.css";
export const metadata:Metadata={title:"Scout — AI jobs",description:"A focused feed for AI, ML and data roles",themeColor:"#0f172a",manifest:"/manifest.webmanifest",appleWebApp:{capable:true,statusBarStyle:"default",title:"Scout"}};
export default function RootLayout({children}:{children:React.ReactNode}){return <html lang="en"><body>{children}</body></html>}
