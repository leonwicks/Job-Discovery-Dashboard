export type Company={id:number;name:string;slug:string;primary_industry?:string|null;secondary_industry?:string|null;company_summary?:string|null};
export type CompanyCard=Company & {active_job_count:number};
export type Job={id:number;title:string;location_raw?:string|null;city?:string|null;workplace_type:string;role_family?:string|null;seniority:string;job_summary?:string|null;date_posted?:string|null;date_discovered:string;company:Company};
export type JobDetail=Job & {application_url?:string|null;source_url:string;salary_raw?:string|null;role_overview:string[];responsibilities:string[];essential_requirements:string[];preferred_requirements:string[];skills:string[]};
const base=process.env.NEXT_PUBLIC_API_URL??"http://localhost:8000/api/v1";
export async function getJobs(params:URLSearchParams):Promise<{items:Job[];total:number}> {const r=await fetch(`${base}/jobs?${params}`,{cache:"no-store"});if(!r.ok)throw Error("Unable to load jobs");return r.json()}
export async function getCompanies(params:URLSearchParams):Promise<CompanyCard[]> {const r=await fetch(`${base}/companies?${params}`,{cache:"no-store"});if(!r.ok)throw Error("Unable to load companies");return r.json()}
export async function getCompany(id:string):Promise<Company>{const r=await fetch(`${base}/companies/${id}`,{cache:"no-store"});if(!r.ok)throw Error("Company not found");return r.json()}
export async function getJob(id:string):Promise<JobDetail>{const r=await fetch(`${base}/jobs/${id}`,{cache:"no-store"});if(!r.ok)throw Error("Job not found");return r.json()}
export const pretty=(text?:string|null)=>text?text.replaceAll("_"," ").replace(/\b\w/g,c=>c.toUpperCase()):"Unspecified";
export const relative=(date:string)=>{const days=Math.max(0,Math.floor((Date.now()-new Date(date).getTime())/86400000));return days===0?"Today":days===1?"Yesterday":`${days} days ago`};
