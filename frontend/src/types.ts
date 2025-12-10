export interface Chapter {
  number: number;
  title: string;
  content: string;
  image: string | null;
}

export interface Story {
  title: string;
  category: string;
  target_age: string;
  cover_image: string | null;
  chapters: Chapter[];
}

export interface Category {
  key: string;
  name: string;
  description: string;
  icon: string;
}

export interface IdeaResponse {
  ideas: string[];
}

