export type Movie = {
  id: string;
  movieId: string;
  title: string;
  poster?: string;
  year?: number;
};


export type WatchedMovie = Movie & {
  rating?: number | null;
  review?: string | null;
};