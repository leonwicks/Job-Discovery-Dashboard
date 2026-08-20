import type { Metadata, Viewport } from "next"; import "./globals.css";
export const metadata:Metadata={title:"Pearl Scout — AI jobs",description:"A considered feed for AI, ML and data roles",manifest:"/manifest.webmanifest",appleWebApp:{capable:true,statusBarStyle:"default",title:"Pearl Scout"}};
export const viewport:Viewport={themeColor:"#E9E3DE"};
export default function RootLayout({children}:{children:React.ReactNode}){return <html lang="en"><body>{children}</body></html>}
