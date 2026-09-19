"use client";

import { useEffect, useState } from "react";
import { UserProfile, useUser, useAuth } from "@clerk/nextjs";
import { toast } from "sonner";

import {
  addActor,
  addDirector,
  addGenre,
  removeActor,
  removeDirector,
  removeGenre,
  getPreferences,
  type Preferences,
} from "@/lib/preferences";

export default function ProfilePage() {
  const { user } = useUser();
  const { getToken } = useAuth();

  const [preferences, setPreferences] =
    useState<Preferences>({
      favoriteGenres: [],
      favoriteActors: [],
      favoriteDirectors: [],
    });

  const [genre, setGenre] = useState("");
  const [actor, setActor] = useState("");
  const [director, setDirector] = useState("");
  const [loading, setLoading] = useState(true);

  const loadPreferences = async () => {
    setLoading(true);
    try {
      const data = await getPreferences(getToken);
      setPreferences(data);
    } catch (error) {
      console.error(error);
      toast.error("Failed to load preferences");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadPreferences();
  }, []);

  const handleAddGenre = async () => {
    if (!genre.trim()) return;
    const value = genre.trim();

    try {
      await addGenre(getToken, value);
      setGenre("");
      await loadPreferences();
      toast.success(`"${value}" added to genres`);
    } catch (error) {
      console.error(error);
      toast.error("Failed to add genre");
    }
  };

  const handleAddActor = async () => {
    if (!actor.trim()) return;
    const value = actor.trim();

    try {
      await addActor(getToken, value);
      setActor("");
      await loadPreferences();
      toast.success(`"${value}" added to actors`);
    } catch (error) {
      console.error(error);
      toast.error("Failed to add actor");
    }
  };

  const handleAddDirector = async () => {
    if (!director.trim()) return
    const value = director.trim();

    try {
      await addDirector(getToken, value);
      setDirector("");
      await loadPreferences();
      toast.success(`"${value}" added to directors`);
    } catch (error) {
      console.error(error);
      toast.error("Failed to add director");
    }
  };

  const handleRemoveGenre = async (genreToRemove: string) => {
    try {
      await removeGenre(getToken, genreToRemove);
      await loadPreferences();
      toast.success(`"${genreToRemove}" removed`);
    } catch (error) {
      console.error(error);
      toast.error("Failed to remove genre");
    }
  };

  const handleRemoveActor = async (actorToRemove: string) => {
    try {
      await removeActor(getToken, actorToRemove);
      await loadPreferences();
      toast.success(`"${actorToRemove}" removed`);
    } catch (error) {
      console.error(error);
      toast.error("Failed to remove actor");
    }
    
  };

  const handleRemoveDirector = async (directorToRemove: string) => {
    try {
      await removeDirector(getToken, directorToRemove);
      await loadPreferences();
      toast.success(`"${directorToRemove}" removed`);
    } catch (error) {
      console.error(error);
      toast.error("Failed to remove director");
    }
  };

  return (
    <div className="w-full">
      <div className="mb-8">
        <h1 className="text-3xl font-bold tracking-tight text-white sm:text-4xl">
          Profile
        </h1>
        <p className="mt-1 text-sm text-neutral-400">
          Manage your account and tune your movie preferences.
        </p>
      </div>

      <div className="flex flex-col gap-6 lg:flex-row">
        <div className="shrink-0 lg:w-fit">
          <UserProfile
            appearance={{
              variables: {
                colorPrimary: "#6366f1",
                colorBackground: "#769a95",
                colorDanger: "#f87171",
                borderRadius: "0.75rem",
                fontFamily: "inherit",
              },
              elements: {
                rootBox: "w-full",
                card: "bg-neutral-900/70 backdrop-blur-md border border-neutral-800 shadow-2xl shadow-black/40 rounded-2xl",
                navbar:
                  "bg-neutral-900/40 border-r border-neutral-800",
                navbarButton:
                  "text-neutral-400 hover:text-white transition-colors",
                navbarButtonActive:
                  "text-white bg-neutral-800/60",
                headerTitle:
                  "text-white text-xl font-bold tracking-tight",
                headerSubtitle: "text-neutral-400",
                profileSectionTitle:
                  "text-white font-semibold",
                profileSectionTitleText:
                  "text-white font-semibold",
                profileSectionContent:
                  "text-neutral-300",
                profileSectionPrimaryButton:
                  "text-indigo-400 hover:text-indigo-300 font-medium transition-colors",
                formFieldLabel:
                  "text-neutral-300 font-medium",
                formFieldInput:
                  "bg-neutral-800 border border-neutral-700 text-white placeholder:text-neutral-500 focus:border-indigo-500 focus:ring-2 focus:ring-indigo-500/30 rounded-lg transition-colors",
                formButtonPrimary:
                  "bg-indigo-600 hover:bg-indigo-500 text-white font-medium rounded-lg shadow-sm transition-colors",
                formButtonReset:
                  "text-neutral-400 hover:text-white transition-colors",
                accordionTriggerButton:
                  "text-white hover:bg-neutral-800/60 rounded-lg transition-colors",
                menuButton:
                  "text-neutral-400 hover:text-white transition-colors",
                badge:
                  "bg-neutral-800 text-neutral-300 border border-neutral-700",
                avatarBox:
                  "ring-2 ring-neutral-700",
              },
            }}
          />
        </div>

        <div className="flex-1 space-y-5">
          {loading ? (
            <>
              {[0, 1, 2].map((i) => (
                <section
                  key={i}
                  className="rounded-2xl border border-neutral-800 bg-neutral-900/60 p-5"
                >
                  <div className="mb-4 h-5 w-40 animate-pulse rounded bg-neutral-800" />
                  <div className="mb-4 h-10 w-full animate-pulse rounded-lg bg-neutral-800" />
                  <div className="flex gap-2">
                    <div className="h-6 w-16 animate-pulse rounded-full bg-neutral-800" />
                    <div className="h-6 w-20 animate-pulse rounded-full bg-neutral-800" />
                  </div>
                </section>
              ))}
            </>
          ) : (
            <>
              <PreferenceSection
                title="Favorite Genres"
                items={preferences.favoriteGenres}
                inputValue={genre}
                onInputChange={setGenre}
                onAdd={handleAddGenre}
                onRemove={handleRemoveGenre}
                placeholder="Add genre"
                emptyText="No favorite genres yet."
              />

              <PreferenceSection
                title="Favorite Actors"
                items={preferences.favoriteActors}
                inputValue={actor}
                onInputChange={setActor}
                onAdd={handleAddActor}
                onRemove={handleRemoveActor}
                placeholder="Add actor"
                emptyText="No favorite actors yet."
              />

              <PreferenceSection
                title="Favorite Directors"
                items={preferences.favoriteDirectors}
                inputValue={director}
                onInputChange={setDirector}
                onAdd={handleAddDirector}
                onRemove={handleRemoveDirector}
                placeholder="Add director"
                emptyText="No favorite directors yet."
              />

              <section className="rounded-2xl border border-neutral-800 bg-neutral-900/60 p-5">
                <h2 className="mb-4 text-lg font-semibold text-white">
                  Account
                </h2>

                <dl className="space-y-3 text-sm">
                  <div className="flex items-center justify-between gap-4 border-b border-neutral-800/60 pb-3">
                    <dt className="text-neutral-400">
                      Username
                    </dt>
                    <dd className="truncate font-medium text-neutral-200">
                      {user?.username ?? "Not set"}
                    </dd>
                  </div>

                  <div className="flex items-center justify-between gap-4">
                    <dt className="text-neutral-400">
                      Email
                    </dt>
                    <dd className="truncate font-medium text-neutral-200">
                      {user
                        ?.primaryEmailAddress
                        ?.emailAddress ??
                        "No email"}
                    </dd>
                  </div>
                </dl>
              </section>
            </>
          )}
        </div>
      </div>
    </div>
  );
}

function PreferenceSection({
  title,
  items,
  inputValue,
  onInputChange,
  onAdd,
  onRemove,
  placeholder,
  emptyText,
}: {
  title: string;
  items: string[];
  inputValue: string;
  onInputChange: (value: string) => void;
  onAdd: () => void;
  onRemove: (item: string) => void;
  placeholder: string;
  emptyText: string;
}) {
  return (
    <section className="rounded-2xl border border-neutral-800 bg-neutral-900/60 p-5">
      <h2 className="mb-4 text-lg font-semibold text-white">
        {title}
      </h2>

      <div className="mb-4 flex gap-2">
        <input
          value={inputValue}
          onChange={(e) =>
            onInputChange(
              e.target.value,
            )
          }
          placeholder={placeholder}
          className="flex-1 rounded-lg border border-neutral-700 bg-neutral-800 px-3.5 py-2 text-sm text-white placeholder:text-neutral-500 transition-colors focus:border-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/30"
        />

        <button
          onClick={onAdd}
          className="rounded-lg bg-indigo-600 px-4 py-2 text-sm font-medium text-white shadow-sm transition-colors hover:bg-indigo-500"
        >
          Add
        </button>
      </div>

      {items.length === 0 ? (
        <p className="text-sm text-neutral-500">
          {emptyText}
        </p>
      ) : (
        <ul className="flex flex-wrap gap-2">
          {items.map((item) => (
            <li
              key={item}
              className="group flex items-center gap-1.5 rounded-full border border-neutral-700 bg-neutral-800/60 py-1 pl-3 pr-1.5 text-sm text-neutral-200 transition-colors hover:border-neutral-600"
            >
              <span>{item}</span>
              <button
                onClick={() => onRemove(item)}
                aria-label={`Remove ${item}`}
                className="flex h-5 w-5 items-center justify-center rounded-full text-neutral-500 transition-colors hover:bg-red-500/20 hover:text-red-400"
              >
                ×
              </button>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}