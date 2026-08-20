import Link from "next/link";
import {BriefcaseBusiness, Building2, Compass, Settings} from "lucide-react";

const items = [["/companies", "Companies", "Employers in view", Building2], ["/jobs", "Jobs", "Your curated feed", BriefcaseBusiness], ["/settings", "Settings", "Collection controls", Settings]] as const;

export function Nav() {
  return <nav className="fixed inset-x-0 bottom-0 z-20 border-t border-[#d4c9bd] bg-[#f7f4f0]/95 px-3 py-2 backdrop-blur lg:inset-y-0 lg:left-0 lg:right-auto lg:w-64 lg:border-r lg:border-t-0 lg:px-5 lg:py-7">
    <div className="mx-auto flex max-w-lg items-center justify-around lg:block lg:max-w-none">
      <Link href="/companies" className="hidden items-center gap-3 px-3 lg:flex"><span className="grid h-11 w-11 place-items-center rounded-2xl bg-[#AF9AC9] text-[#292727]"><Compass size={21}/></span><span><span className="block text-lg font-bold tracking-tight">Pearl Scout</span><span className="text-xs text-[#766e67]">Opportunity, refined</span></span></Link>
      <div className="flex w-full justify-around lg:mt-12 lg:block lg:space-y-2">{items.map(([href, label, detail, Icon]) => <Link key={href} href={href} className="group flex min-w-20 flex-col items-center gap-1 rounded-2xl px-3 py-2 text-xs font-semibold text-[#766e67] transition hover:bg-[#E3C49B]/45 hover:text-[#292727] lg:flex-row lg:gap-3 lg:px-4 lg:py-3 lg:text-sm"><Icon size={19}/><span className="lg:flex-1">{label}<span className="hidden text-xs font-normal text-[#948a82] lg:block">{detail}</span></span></Link>)}</div>
      <p className="mt-auto hidden px-4 pb-2 text-xs leading-5 text-[#766e67] lg:block">A quieter way to keep an eye on AI, ML and data roles.</p>
    </div>
  </nav>;
}
