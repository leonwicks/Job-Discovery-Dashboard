import {describe,expect,it} from "vitest";
import {pretty} from "../lib/api";
describe("job presentation",()=>{it("formats taxonomy labels",()=>expect(pretty("machine_learning_engineer")).toBe("Machine Learning Engineer"))})
