import React from "react";

export default class ErrorBoundary extends React.Component {
  constructor(props) {
    super(props);
    this.state = { error: null };
  }

  static getDerivedStateFromError(error) {
    return { error };
  }

  componentDidCatch(error, info) {
    console.error("App render error", error, info);
  }

  render() {
    if (this.state.error) {
      return (
        <main className="auth-page">
          <section className="auth-panel">
            <h1>Something went wrong</h1>
            <p>{this.state.error.message}</p>
            <button
              type="button"
              onClick={() => {
                localStorage.clear();
                window.location.href = "/login";
              }}
            >
              Reset and reload
            </button>
          </section>
        </main>
      );
    }

    return this.props.children;
  }
}
