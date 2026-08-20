import Link from "next/link";
import {ArrowLeft, Building2} from "lucide-react";
import {Nav} from "@/components/nav";
import {JobCard} from "@/components/job-card";
import {getCompany, getJobs} from "@/lib/api";

export default async function CompanyDetail({params,searchParams}:{params:Promise<{id:string}>;searchParams:Promise<Record<string,string|undefined>>}) {
  const {id}=await params;
  const filters=new URLSearchParams(Object.entries(await searchParams).filter((x):x is [string,string]=>typeof x[1]==="string"));
  const jobsParams=new URLSearchParams(filters);
  jobsParams.set("company",id);
  jobsParams.set("page_size","100");
  const [company,jobs]=await Promise.all([getCompany(id),getJobs(jobsParams)]);
  const query=filters.toString();
  return <main className="app-main"><div className="mx-auto max-w-5xl">
    <Link href={`/companies${query?`?${query}`:""}`} className="inline-flex items-center gap-2 text-sm font-bold text-[#766e67] transition hover:text-[#292727]"><ArrowLeft size={16}/>All companies</Link>
    <header className="surface mt-6 overflow-hidden"><div className="bg-[#E3C49B]/30 p-6 sm:p-8"><div className="flex items-center gap-4"><span className="grid h-12 w-12 shrink-0 place-items-center rounded-2xl bg-[#f7f4f0] text-[#666161]"><Building2 size={22}/></span><div><h1 className="text-3xl font-bold tracking-[-0.04em] sm:text-5xl">{company.name}</h1><p className="mt-1 text-sm font-bold text-[#A5937B]">{company.primary_industry??"Industry pending"}</p></div></div><p className="mt-6 max-w-3xl leading-7 text-[#4f4b48]">{company.company_summary??"Company information is being prepared from the available job-listing evidence."}</p></div></header>
    <section className="mt-8"><div className="mb-4 flex items-center justify-between"><h2 className="section-title">Open roles</h2><span className="text-sm text-[#766e67]">{jobs.total} {jobs.total===1?"role":"roles"} matching your filters</span></div><div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">{jobs.items.map(job=><JobCard key={job.id} job={job}/>)}</div>{!jobs.items.length&&<div className="surface border-dashed p-10 text-center"><h2 className="text-lg font-bold">No matching roles</h2><p className="mt-2 text-sm text-[#666161]">Return to the company index and adjust your filters.</p></div>}</section>
  </div><Nav/></main>;
}
