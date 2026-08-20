import {Suspense} from "react";
import {redirect} from "next/navigation";
import {Nav} from "@/components/nav";
import {Filters} from "@/components/filters";
import {JobCard} from "@/components/job-card";
import {getJobs} from "@/lib/api";

export default async function Jobs({searchParams}:{searchParams:Promise<Record<string,string|undefined>>}) {
  const p=new URLSearchParams(Object.entries(await searchParams).filter((x):x is [string,string]=>typeof x[1]==="string"));
  if(!p.has("location")){p.set("location","London");redirect(`/jobs?${p}`)}
  let data;try{data=await getJobs(p)}catch{data={items:[],total:0}}
  return <main className="app-main"><div className="mx-auto max-w-6xl"><header className="grid gap-5 lg:grid-cols-[1fr_auto] lg:items-end"><div><p className="text-xs font-bold uppercase tracking-[0.2em] text-[#766e67]">Your decision feed</p><h1 className="mt-3 text-4xl font-bold tracking-[-0.04em] sm:text-5xl">Find work with<br/><span className="text-[#A5937B]">real signal.</span></h1><p className="mt-4 max-w-xl text-base leading-7 text-[#666161]">A considered collection of AI, ML and data opportunities from companies worth watching.</p></div><div className="surface bg-[#666161] p-5 text-[#f7f4f0]"><p className="text-xs font-bold uppercase tracking-[0.16em] text-[#E3C49B]">Active roles</p><p className="mt-1 text-4xl font-bold">{data.total}</p><p className="mt-1 text-sm text-[#E9E3DE]">Matched to your London feed</p></div></header><section className="surface mt-8 p-3 sm:p-4"><form><label className="sr-only" htmlFor="search">Search jobs</label><input id="search" name="search" defaultValue={p.get("search")??""} placeholder="Search roles, companies, skills…" className="pearl-input w-full"/></form><div className="mt-3"><Suspense><Filters/></Suspense></div></section><section className="mt-8"><div className="mb-4 flex items-center justify-between"><h2 className="section-title">Latest opportunities</h2><span className="text-sm text-[#766e67]">{data.total} roles</span></div><div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">{data.items.map(job=><JobCard key={job.id} job={job}/>)}</div>{!data.items.length&&<div className="surface mt-8 border-dashed p-10 text-center"><h2 className="text-lg font-bold">No matching roles yet</h2><p className="mt-2 text-sm text-[#666161]">Try adjusting your filters or refresh the collection from Settings.</p></div>}</section></div><Nav/></main>
}
