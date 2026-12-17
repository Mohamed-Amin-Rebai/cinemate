import { SignIn } from "@clerk/nextjs";

export default function Page() {
  return (
    <div className="relative flex min-h-screen items-center justify-center overflow-hidden bg-neutral-950 px-4 py-12">
      {/* Ambient glow background */}
      <div
        aria-hidden
        className="pointer-events-none absolute inset-0 flex items-center justify-center"
      >
        <div className="h-[500px] w-[500px] rounded-full bg-indigo-600/20 blur-[120px]" />
      </div>

      {/* Subtle grid overlay */}
      <div
        aria-hidden
        className="pointer-events-none absolute inset-0 bg-[linear-gradient(to_right,rgba(255,255,255,0.03)_1px,transparent_1px),linear-gradient(to_bottom,rgba(255,255,255,0.03)_1px,transparent_1px)] bg-[size:48px_48px]"
      />

      <div className="relative z-10 w-full max-w-md">
        <SignIn
          appearance={{
            variables: {
              colorPrimary: "#6366f1",
              colorBackground: "#fafce9",
              colorDanger: "#f87171",
              borderRadius: "0.75rem",
              fontFamily: "inherit",
            },

            elements: {
              rootBox: "w-full",
              card: "bg-neutral-900/70 backdrop-blur-md border border-neutral-800 shadow-2xl shadow-black/40 rounded-2xl",
              headerTitle: "text-white text-2xl font-bold tracking-tight",
              headerSubtitle: "text-neutral-400",
              socialButtonsBlockButton:
                "bg-neutral-800 border border-neutral-700 text-neutral-200 hover:bg-neutral-700 transition-colors rounded-lg",
              socialButtonsBlockButtonText: "text-neutral-200 font-medium",
              dividerLine: "bg-neutral-800",
              dividerText: "text-neutral-500",
              formFieldLabel: "text-neutral-300 font-medium",
              formFieldInput:
                "bg-neutral-800 border border-neutral-700 text-white placeholder:text-neutral-500 focus:border-indigo-500 focus:ring-2 focus:ring-indigo-500/30 rounded-lg transition-colors",
              formButtonPrimary:
                "bg-indigo-600 hover:bg-indigo-500 text-white font-medium rounded-lg shadow-sm transition-colors",
              footerActionText: "text-neutral-400",
              footerActionLink:
                "text-indigo-400 hover:text-indigo-300 font-medium transition-colors",
              identityPreviewText: "text-neutral-200",
              identityPreviewEditButton: "text-indigo-400 hover:text-indigo-300",
              formFieldErrorText: "text-red-400",
              alertText: "text-neutral-200",
            },
          }}
        />
      </div>
    </div>
  );
}