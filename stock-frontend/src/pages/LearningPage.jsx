import { useState } from "react";
import {
  Play, BookOpen, TrendingUp, BarChart2, PieChart,
  DollarSign, Lightbulb, GraduationCap, ExternalLink,
  FileText, ChevronRight,
} from "lucide-react";
import "./LearningPage.css";

// ─────────────────────────────────────────────────────────────────────────────
// VIDEO DATA  (plain JS array – no database, no API)
// ─────────────────────────────────────────────────────────────────────────────
const VIDEOS = [
  // Beginner Investing Concepts
  {
    id: 1,
    title: "Stock Market 101: How the Stock Market Actually Works",
    description: "A clear, jargon-free explanation of what stocks are, how exchanges work, and why prices move up and down every day.",
    category: "Beginner",
    videoId: "p6AuKYx6Xqs",
    youtubeUrl: "https://www.youtube.com/watch?v=p6AuKYx6Xqs",
  },
  {
    id: 2,
    title: "Bull vs. Bear Markets: What Every Investor Must Know",
    description: "Learn the difference between bull and bear market cycles and how to position your portfolio profitably in each.",
    category: "Beginner",
    videoId: "CsNMIfKH8P4",
    youtubeUrl: "https://www.youtube.com/watch?v=CsNMIfKH8P4",
  },
  {
    id: 3,
    title: "Market Cap Explained: Large, Mid and Small Cap Stocks",
    description: "Why market capitalisation matters when selecting stocks and how different cap sizes behave across market conditions.",
    category: "Beginner",
    videoId: "Xn7KWR9EOGQ",
    youtubeUrl: "https://www.youtube.com/watch?v=Xn7KWR9EOGQ",
  },

  // Fundamental Analysis
  {
    id: 4,
    title: "How to Analyze a Stock: Fundamental Analysis Explained",
    description: "A complete beginner-to-intermediate guide covering P/E, EPS, revenue growth, ROE and other key fundamentals.",
    category: "Fundamentals",
    videoId: "9TM8IfREkMI",
    youtubeUrl: "https://www.youtube.com/watch?v=9TM8IfREkMI",
  },
  {
    id: 5,
    title: "Reading Financial Statements Like a Pro",
    description: "Understand the income statement, balance sheet and cash flow statement to uncover the true health of any company.",
    category: "Fundamentals",
    videoId: "eynxyoKgpng",
    youtubeUrl: "https://www.youtube.com/watch?v=eynxyoKgpng",
  },
  {
    id: 6,
    title: "Warren Buffett's Long-Term Investing Strategy Explained",
    description: "Discover the core principles behind value investing and how compound growth builds lasting wealth over decades.",
    category: "Fundamentals",
    videoId: "f5j9v9dSWte",
    youtubeUrl: "https://www.youtube.com/watch?v=f5j9v9dSWte",
  },

  // Technical Analysis
  {
    id: 7,
    title: "Technical Analysis Crash Course for Stock Traders",
    description: "Charts, candlesticks, moving averages and volume — the essential technical tools every trader should master.",
    category: "Technical",
    videoId: "wg9k6JU9IKo",
    youtubeUrl: "https://www.youtube.com/watch?v=wg9k6JU9IKo",
  },
  {
    id: 8,
    title: "How to Use Stop-Loss Orders Effectively",
    description: "A practical guide to setting stop-loss levels to limit downside risk while still letting your winners run.",
    category: "Technical",
    videoId: "PHe0bXAIuk0",
    youtubeUrl: "https://www.youtube.com/watch?v=PHe0bXAIuk0",
  },
  {
    id: 9,
    title: "Support & Resistance Levels: The Trader's Roadmap",
    description: "How to identify and use key price levels to make higher-probability entry and exit decisions in any market.",
    category: "Technical",
    videoId: "gvkqT62Ode0",
    youtubeUrl: "https://www.youtube.com/watch?v=gvkqT62Ode0",
  },

  // Investing Strategy
  {
    id: 10,
    title: "Index Funds vs. Stock Picking: Which Wins Long-Term?",
    description: "A data-driven comparison of passive index investing versus active stock selection over 10, 20 and 30-year horizons.",
    category: "Investing",
    videoId: "lNdOtlpmH5U",
    youtubeUrl: "https://www.youtube.com/watch?v=lNdOtlpmH5U",
  },
  {
    id: 11,
    title: "Dollar-Cost Averaging: The Power of Consistent Investing",
    description: "Why investing a fixed amount regularly outperforms lump-sum strategies for most retail investors over time.",
    category: "Investing",
    videoId: "QL0KzxPqtHQ",
    youtubeUrl: "https://www.youtube.com/watch?v=QL0KzxPqtHQ",
  },
  {
    id: 12,
    title: "How to Build a Diversified Stock Portfolio from Scratch",
    description: "Step-by-step walkthrough of constructing a balanced portfolio across sectors, market caps and geographies.",
    category: "Investing",
    videoId: "xudB4S_3lyY",
    youtubeUrl: "https://www.youtube.com/watch?v=xudB4S_3lyY",
  },
  {
    id: 13,
    title: "Dividend Investing: Build Passive Income from Stocks",
    description: "How to identify reliable dividend-paying companies and build a portfolio that generates consistent cash flow.",
    category: "Investing",
    videoId: "ARrNYyJEnFI",
    youtubeUrl: "https://www.youtube.com/watch?v=ARrNYyJEnFI",
  },
  {
    id: 14,
    title: "Asset Allocation Strategies for Every Life Stage",
    description: "How your ideal stock/bond/cash mix should evolve as you move from your 20s through to retirement.",
    category: "Investing",
    videoId: "2MGUgCFaClM",
    youtubeUrl: "https://www.youtube.com/watch?v=2MGUgCFaClM",
  },
  {
    id: 15,
    title: "Risk Management Masterclass for Stock Investors",
    description: "Learn how to protect your capital with stop-losses, position sizing, and diversification strategies used by professional traders.",
    category: "Investing",
    videoId: "sX12NNkMK8g",
    youtubeUrl: "https://www.youtube.com/watch?v=sX12NNkMK8g",
  },
];

// ─────────────────────────────────────────────────────────────────────────────
// ARTICLE DATA  (plain JS array – no database, no API)
// ─────────────────────────────────────────────────────────────────────────────
const ARTICLES = [
  {
    id: 1,
    title: "How the Stock Market Works",
    description: "A comprehensive primer on stock exchanges, how shares are bought and sold, and why prices change — perfect for anyone just starting out.",
    category: "Stock Market Basics",
    source: "Investopedia",
    url: "https://www.investopedia.com/articles/investing/082614/how-stock-market-works.asp",
  },
  {
    id: 2,
    title: "Price-to-Earnings (P/E) Ratio: Definition & Examples",
    description: "Learn what the P/E ratio means, how to calculate it, and how investors use it to decide whether a stock is cheap or expensive.",
    category: "Fundamental Analysis",
    source: "Investopedia",
    url: "https://www.investopedia.com/terms/p/price-earningsratio.asp",
  },
  {
    id: 3,
    title: "Fundamental Analysis: Principles, Types & How to Use It",
    description: "An in-depth guide to evaluating a company's intrinsic value using financial statements, economic indicators and qualitative factors.",
    category: "Fundamental Analysis",
    source: "Investopedia",
    url: "https://www.investopedia.com/terms/f/fundamentalanalysis.asp",
  },
  {
    id: 4,
    title: "Technical Analysis: A Beginner's Guide",
    description: "Understand the core concepts of technical analysis — price charts, trend lines, indicators — and how traders use them to time the market.",
    category: "Technical Analysis",
    source: "Investopedia",
    url: "https://www.investopedia.com/terms/t/technicalanalysis.asp",
  },
  {
    id: 5,
    title: "Market Capitalisation: What It Means and Why It Matters",
    description: "Why market cap is one of the most important metrics for classifying stocks and comparing company sizes across the market.",
    category: "Stock Market Basics",
    source: "Investopedia",
    url: "https://www.investopedia.com/terms/m/marketcapitalization.asp",
  },
  {
    id: 6,
    title: "An Introduction to Diversification",
    description: "How spreading investments across asset classes, sectors and geographies reduces portfolio risk without necessarily sacrificing returns.",
    category: "Portfolio Diversification",
    source: "Investopedia",
    url: "https://www.investopedia.com/investing/importance-diversification/",
  },
  {
    id: 7,
    title: "Risk Management Techniques for Active Traders",
    description: "From stop-loss orders to position sizing and the risk/reward ratio — practical strategies to protect your capital in volatile markets.",
    category: "Risk Management",
    source: "Investopedia",
    url: "https://www.investopedia.com/articles/trading/09/risk-management.asp",
  },
  {
    id: 8,
    title: "How to Invest in Stocks: A Beginner's Guide",
    description: "A step-by-step roadmap from opening a brokerage account to building your first stock portfolio, written for complete beginners.",
    category: "Investing",
    source: "The Motley Fool",
    url: "https://www.fool.com/investing/how-to-invest/stocks/",
  },
  {
    id: 9,
    title: "Stocks and Bonds — Khan Academy",
    description: "Free, bite-sized video lessons from Khan Academy covering stock basics, bonds, mutual funds and how financial markets function.",
    category: "Stock Market Basics",
    source: "Khan Academy",
    url: "https://www.khanacademy.org/economics-finance-domain/core-finance/stock-and-bonds",
  },
  {
    id: 10,
    title: "What Is Dividend Investing and How Does It Work?",
    description: "Everything you need to know about dividend stocks — from yield and payout ratios to DRIP programs and tax implications.",
    category: "Investing",
    source: "NerdWallet",
    url: "https://www.nerdwallet.com/article/investing/what-are-dividends",
  },
];

// ─────────────────────────────────────────────────────────────────────────────
// CONFIG: categories, colours, icons
// ─────────────────────────────────────────────────────────────────────────────
const VIDEO_CATEGORIES = [
  { label: "All",          icon: BookOpen   },
  { label: "Beginner",     icon: GraduationCap },
  { label: "Fundamentals", icon: BarChart2   },
  { label: "Technical",    icon: TrendingUp  },
  { label: "Investing",    icon: PieChart    },
];

const ARTICLE_CATEGORIES = [
  { label: "All" },
  { label: "Stock Market Basics" },
  { label: "Fundamental Analysis" },
  { label: "Technical Analysis" },
  { label: "Portfolio Diversification" },
  { label: "Risk Management" },
  { label: "Investing" },
];

const CATEGORY_COLORS = {
  Beginner:              { bg: "#f5f0ff", color: "#6b2fa0", dot: "#9b59b6" },
  Fundamentals:          { bg: "#eaf7f1", color: "#0d7a52", dot: "#11875d" },
  Technical:             { bg: "#f0f7ff", color: "#1961b0", dot: "#2d7dd2" },
  Investing:             { bg: "#f0efff", color: "#4a43e0", dot: "#635bff" },
  "Stock Market Basics": { bg: "#f5f0ff", color: "#6b2fa0", dot: "#9b59b6" },
  "Fundamental Analysis":{ bg: "#eaf7f1", color: "#0d7a52", dot: "#11875d" },
  "Technical Analysis":  { bg: "#f0f7ff", color: "#1961b0", dot: "#2d7dd2" },
  "Portfolio Diversification": { bg: "#fff8e6", color: "#9a6800", dot: "#e5a321" },
  "Risk Management":     { bg: "#fff0f2", color: "#c5384a", dot: "#d84a57" },
};

const SOURCE_COLORS = {
  "Investopedia": { bg: "#fff4e6", color: "#b85c00" },
  "The Motley Fool": { bg: "#eaf7f1", color: "#0d7a52" },
  "Khan Academy":  { bg: "#f0efff", color: "#4a43e0" },
  "NerdWallet":    { bg: "#f0f7ff", color: "#1961b0" },
};

// ─────────────────────────────────────────────────────────────────────────────
// VIDEO CARD
// ─────────────────────────────────────────────────────────────────────────────
function VideoCard({ video }) {
  const [imgError, setImgError] = useState(false);
  const thumbUrl = imgError
    ? `https://img.youtube.com/vi/${video.videoId}/hqdefault.jpg`
    : `https://img.youtube.com/vi/${video.videoId}/maxresdefault.jpg`;
  const colors = CATEGORY_COLORS[video.category] || { bg: "#f5f7fb", color: "#526079", dot: "#8992a4" };

  return (
    <article
      className="learn-card"
      onClick={() => window.open(video.youtubeUrl, "_blank", "noopener,noreferrer")}
    >
      {/* Thumbnail */}
      <div className="learn-card-thumb">
        <img
          src={thumbUrl}
          alt={video.title}
          onError={() => setImgError(true)}
          loading="lazy"
        />
        <div className="learn-play-overlay">
          <span className="learn-play-btn">
            <Play size={22} fill="white" strokeWidth={0} />
          </span>
        </div>
      </div>

      {/* Body */}
      <div className="learn-card-body">
        <span
          className="learn-category-badge"
          style={{ background: colors.bg, color: colors.color }}
        >
          <span className="learn-badge-dot" style={{ background: colors.dot }} />
          {video.category}
        </span>

        <h3 className="learn-card-title">{video.title}</h3>
        <p className="learn-card-desc">{video.description}</p>

        <button
          className="button learn-action-btn"
          onClick={(e) => {
            e.stopPropagation();
            window.open(video.youtubeUrl, "_blank", "noopener,noreferrer");
          }}
        >
          <Play size={13} fill="white" strokeWidth={0} />
          Watch Video
        </button>
      </div>
    </article>
  );
}

// ─────────────────────────────────────────────────────────────────────────────
// ARTICLE CARD
// ─────────────────────────────────────────────────────────────────────────────
function ArticleCard({ article }) {
  const catColors = CATEGORY_COLORS[article.category] || { bg: "#f5f7fb", color: "#526079", dot: "#8992a4" };
  const srcColors = SOURCE_COLORS[article.source] || { bg: "#f5f7fb", color: "#526079" };

  return (
    <article
      className="learn-card learn-article-card"
      onClick={() => window.open(article.url, "_blank", "noopener,noreferrer")}
    >
      {/* Article icon header */}
      <div className="learn-article-header">
        <span className="learn-article-icon">
          <FileText size={22} />
        </span>
        <span
          className="learn-category-badge"
          style={{ background: catColors.bg, color: catColors.color }}
        >
          <span className="learn-badge-dot" style={{ background: catColors.dot }} />
          {article.category}
        </span>
      </div>

      {/* Body */}
      <div className="learn-card-body">
        <h3 className="learn-card-title">{article.title}</h3>
        <p className="learn-card-desc">{article.description}</p>

        <div className="learn-article-footer">
          <span
            className="learn-source-badge"
            style={{ background: srcColors.bg, color: srcColors.color }}
          >
            {article.source}
          </span>

          <button
            className="button learn-action-btn learn-read-btn"
            onClick={(e) => {
              e.stopPropagation();
              window.open(article.url, "_blank", "noopener,noreferrer");
            }}
          >
            <ExternalLink size={13} />
            Read Article
          </button>
        </div>
      </div>
    </article>
  );
}

// ─────────────────────────────────────────────────────────────────────────────
// SECTION HEADER  (replicates the .section-title pattern from App.css)
// ─────────────────────────────────────────────────────────────────────────────
function SectionHeader({ icon: Icon, iconClass, title, subtitle }) {
  return (
    <div className="section-title learn-section-header">
      <span className={`trend-icon ${iconClass}`}>{Icon && <Icon size={20} />}</span>
      <div>
        <h2>{title}</h2>
        <p>{subtitle}</p>
      </div>
    </div>
  );
}

// ─────────────────────────────────────────────────────────────────────────────
// PAGE
// ─────────────────────────────────────────────────────────────────────────────
export default function LearningPage() {
  const [videoCategory, setVideoCategory]     = useState("All");
  const [articleCategory, setArticleCategory] = useState("All");

  const filteredVideos = videoCategory === "All"
    ? VIDEOS
    : VIDEOS.filter((v) => v.category === videoCategory);

  const filteredArticles = articleCategory === "All"
    ? ARTICLES
    : ARTICLES.filter((a) => a.category === articleCategory);

  return (
    <div className="learn-page-root">
      {/* ── HERO BANNER ──────────────────────────────────────────────────────── */}
      <section className="hero learn-hero">
        <div>
          <span className="eyebrow">INVESTOR EDUCATION · CURATED CONTENT</span>
          <h1>Learning Center</h1>
          <p>
            Learn the stock market from beginner concepts to advanced analysis —
            videos and articles, all in one place.
          </p>
        </div>
        <div className="learn-hero-stats">
          <div className="learn-stat">
            <strong>{VIDEOS.length}</strong>
            <span>Videos</span>
          </div>
          <div className="learn-stat-divider" />
          <div className="learn-stat">
            <strong>{ARTICLES.length}</strong>
            <span>Articles</span>
          </div>
          <div className="learn-stat-divider" />
          <div className="learn-stat">
            <strong>{VIDEO_CATEGORIES.length - 1}</strong>
            <span>Topics</span>
          </div>
        </div>
      </section>

      {/* ── VIDEO SECTION ────────────────────────────────────────────────────── */}
      <div className="learn-section">
        <div className="learn-section-top">
          <SectionHeader
            icon={Play}
            iconClass="gain"
            title="Video Learning"
            subtitle="Learn through carefully selected stock-market videos."
          />

          {/* Video category chips */}
          <div className="learn-filter-bar">
            {VIDEO_CATEGORIES.map(({ label, icon: Icon }) => (
              <button
                key={label}
                className={`learn-chip${videoCategory === label ? " active" : ""}`}
                onClick={() => setVideoCategory(label)}
              >
                <Icon size={13} />
                {label}
                <span className="learn-chip-count">
                  {label === "All"
                    ? VIDEOS.length
                    : VIDEOS.filter((v) => v.category === label).length}
                </span>
              </button>
            ))}
          </div>
        </div>

        {/* Results bar */}
        <div className="learn-results-bar">
          <span className="stock-count">
            {filteredVideos.length} video{filteredVideos.length !== 1 ? "s" : ""}
          </span>
          {videoCategory !== "All" && (
            <button
              className="button ghost learn-clear-btn"
              onClick={() => setVideoCategory("All")}
            >
              Clear filter
            </button>
          )}
        </div>

        {/* Video grid */}
        <div className="learn-grid">
          {filteredVideos.map((video) => (
            <VideoCard key={video.id} video={video} />
          ))}
        </div>
      </div>

      {/* ── ARTICLES SECTION ─────────────────────────────────────────────────── */}
      <div className="learn-section">
        <div className="learn-section-top">
          <SectionHeader
            icon={FileText}
            iconClass="ai-icon"
            title="Articles & Resources"
            subtitle="Explore useful stock-market articles from reputable financial sources."
          />

          {/* Article category chips */}
          <div className="learn-filter-bar">
            {ARTICLE_CATEGORIES.map(({ label }) => (
              <button
                key={label}
                className={`learn-chip${articleCategory === label ? " active" : ""}`}
                onClick={() => setArticleCategory(label)}
              >
                {label}
                <span className="learn-chip-count">
                  {label === "All"
                    ? ARTICLES.length
                    : ARTICLES.filter((a) => a.category === label).length}
                </span>
              </button>
            ))}
          </div>
        </div>

        {/* Results bar */}
        <div className="learn-results-bar">
          <span className="stock-count">
            {filteredArticles.length} article{filteredArticles.length !== 1 ? "s" : ""}
          </span>
          {articleCategory !== "All" && (
            <button
              className="button ghost learn-clear-btn"
              onClick={() => setArticleCategory("All")}
            >
              Clear filter
            </button>
          )}
        </div>

        {/* Article grid */}
        <div className="learn-grid">
          {filteredArticles.map((article) => (
            <ArticleCard key={article.id} article={article} />
          ))}
        </div>
      </div>
    </div>
  );
}
