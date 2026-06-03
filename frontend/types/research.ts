export type ResearchDepth = "quick" | "medium" | "deep";

export type SearchResult = {
  title: string;
  url: string;
  content: string;
  source: string;
};

export type ResearchResponse = {
  report: string;
  citations: string[];
  tasks_completed: number;
  tasks: string[];
  sources: SearchResult[];
};

export type StreamEvent = {
  event: "progress" | "complete" | "error";
  message: string;
  data?: Partial<ResearchResponse> & { tasks?: string[] };
};
