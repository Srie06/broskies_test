import {
  benefitIcon1,
  benefitIcon2,
  benefitIcon3,
  benefitIcon4,
  benefitImage2,
  chromecast,
  disc02,
  discord,
  discordBlack,
  facebook,
  figma,
  file02,
  framer,
  homeSmile,
  instagram,
  notification2,
  notification3,
  notification4,
  notion,
  photoshop,
  plusSquare,
  protopie,
  raindrop,
  recording01,
  recording03,
  roadmap1,
  roadmap2,
  roadmap3,
  roadmap4,
  searchMd,
  slack,
  security,
  user,
  scoring,
  search,
  sliders04,
  telegram,
  twitter,
  yourlogo,
  broskies,
  insights,
  github,
  linkedin,
  leetcode,
  hackerrank,
  stackoverflow,
  reddit,
  geeksforgeeks,
  medium,
} from "../assets";

export const scan_myself_And_other = [
  {
    id: "0",
    icon: user,
    title: "Scan Myself",
    description: "Connect your GitHub account and analyze your repositories.",
    buttonText: "Connect GitHub",
    color: "bg-color-1",
  },
  {
    id: "1",
    icon: search,
    title: "Scan Others",
    description: "Analyze any GitHub profile or repository.",
    buttonText: "Start Analysis",
    color: "bg-color-2",
  },
];

export const scanner = [
  {
    id: "0",
    title: "Security",
    icon: security,
    text: "Automated vulnerability detection and security evaluation",
  },
  {
    id: "1",
    title: "Skill Insights",
    icon: scoring,
    text: "Detailed breakdown of programming languages and skills",
  },
  {
    id: "2",
    title: "Scoring",
    icon: insights,
    text: "Comprehensive code quality analysis with detailed metrics",
  },
];

export const navigation = [
  {
    id: "0",
    title: "Features",
    url: "#features",
  },
  {
    id: "1",
    title: "Pricing",
    url: "#pricing",
  },
  {
    id: "2",
    title: "How to use",
    url: "#how-to-use",
  },
  {
    id: "3",
    title: "Roadmap",
    url: "#roadmap",
  },
  {
    id: "4",
    title: "New account",
    url: "#signup",
    onlyMobile: true,
  },
  {
    id: "5",
    title: "Sign in",
    url: "#login",
    onlyMobile: true,
  },
];

export const heroIcons = [homeSmile, file02, searchMd, plusSquare];

export const notificationImages = [notification4, notification3, notification2];

export const companyLogos = [broskies, broskies, broskies, broskies, broskies];

export const brainwaveServices = [
  "Code analysis",
  "ACID scoring",
  "Developer insights",
];

export const brainwaveServicesIcons = [
  recording03,
  recording01,
  disc02,
  chromecast,
  sliders04,
];

export const roadmap = [
  {
    id: "0",
    title: "voice Integration",
    text: "Enable seamless GitHub repository scanning and analysis, making it easier for developers to showcase their skills.",
    date: "May 2023",
    status: "done",
    imageUrl: roadmap1,
    colorful: true,
  },
  {
    id: "1",
    title: "ACID Scoring System",
    text: "Implement comprehensive ACID scoring for Architecture, Code Quality, Innovation, and Documentation assessment.",
    date: "May 2023",
    status: "progress",
    imageUrl: roadmap2,
  },
  {
    id: "2",
    title: "Recruitment Dashboard",
    text: "Allow HR professionals to discover, evaluate, and compare developer profiles with advanced filtering options.",
    date: "May 2023",
    status: "done",
    imageUrl: roadmap3,
  },
  {
    id: "3",
    title: "AI-Powered Insights",
    text: "Leverage AI to provide detailed code analysis, skill recommendations, and hiring insights for better decision making.",
    date: "May 2023",
    status: "progress",
    imageUrl: roadmap4,
  },
];

export const collabText =
  "With intelligent code analysis and comprehensive developer insights, it's the perfect solution for companies looking to hire smarter.";

export const collabContent = [
  {
    id: "0",
    title: "Seamless Integration",
    text: collabText,
  },
  {
    id: "1",
    title: "Smart Automation",
  },
  {
    id: "2",
    title: "Top-notch Security",
  },
];

export const collabApps = [
  {
    id: "0",
    title: "Medium",
    icon: medium,
    width: 45,
    height: 36,
  },
  {
    id: "1",
    title: "Github",
    icon: github,
    width: 34,
    height: 36,
  },
  {
    id: "2",
    title: "LinkedIn",
    icon: linkedin,
    width: 36,
    height: 28,
  },
  {
    id: "3",
    title: "Leetcode",
    icon: leetcode,
    width: 34,
    height: 35,
  },
  {
    id: "4",
    title: "HackerRank",
    icon: hackerrank,
    width: 34,
    height: 34,
  },
  {
    id: "5",
    title: "StackOverflow",
    icon: stackoverflow,
    width: 34,
    height: 34,
  },
  {
    id: "6",
    title: "Reddit",
    icon: reddit,
    width: 26,
    height: 34,
  },
  {
    id: "7",
    title: "GeeksforGeeks",
    icon: geeksforgeeks,
    width: 38,
    height: 32,
  },
];

export const pricing = [
  {
    id: "0",
    title: "Developer",
    description: "Repository scanning, ACID scoring, skill insights",
    price: "0",
    features: [
      "Scan up to 5 repositories per month",
      "Basic ACID scoring and code quality insights",
      "Personal developer dashboard and profile",
    ],
  },
  {
    id: "1",
    title: "Professional",
    description: "Unlimited scans, advanced analytics, priority support",
    price: "29",
    features: [
      "Unlimited repository scans and analysis",
      "Advanced analytics and skill roadmaps",
      "Priority support and API access",
    ],
  },
  {
    id: "2",
    title: "Enterprise",
    description: "HR dashboard, team management, bulk candidate analysis",
    price: null,
    features: [
      "Complete HR dashboard with candidate discovery",
      "Bulk candidate analysis and comparison tools",
      "Custom integrations and dedicated support",
    ],
  },
];

export const benefits = [
  {
    id: "0",
    title: "Code Quality Analysis",
    text: "Get comprehensive insights into code quality, architecture, and best practices across all your repositories.",
    backgroundUrl: "./src/assets/benefits/card-1.svg",
    iconUrl: benefitIcon1,
    imageUrl: benefitImage2,
  },
  {
    id: "1",
    title: "C.O.D.E Scoring System",
    text: "Our advanced C.O.D.E scoring evaluates Architecture, Code Quality, Innovation, and Documentation for accurate assessment.",
    backgroundUrl: "./src/assets/benefits/card-2.svg",
    iconUrl: benefitIcon2,
    imageUrl: benefitImage2,
    light: true,
  },
  {
    id: "2",
    title: "Developer Discovery",
    text: "Find and evaluate top developers based on actual code quality rather than just resumes and interviews.",
    backgroundUrl: "./src/assets/benefits/card-3.svg",
    iconUrl: benefitIcon3,
    imageUrl: benefitImage2,
  },
  {
    id: "3",
    title: "Real-time Insights",
    text: "Get instant analysis and insights about developer skills, technology stack, and code quality metrics.",
    backgroundUrl: "./src/assets/benefits/card-4.svg",
    iconUrl: benefitIcon4,
    imageUrl: benefitImage2,
    light: true,
  },
  {
    id: "4",
    title: "Skill Assessment",
    text: "Comprehensive skill mapping and technology stack analysis to understand developer capabilities.",
    backgroundUrl: "./src/assets/benefits/card-5.svg",
    iconUrl: benefitIcon1,
    imageUrl: benefitImage2,
  },
  {
    id: "5",
    title: "Hiring Intelligence",
    text: "Make data-driven hiring decisions with detailed analytics and performance metrics for better outcomes.",
    backgroundUrl: "./src/assets/benefits/card-6.svg",
    iconUrl: benefitIcon2,
    imageUrl: benefitImage2,
  },
];

export const socials = [
  {
    id: "0",
    title: "Discord",
    iconUrl: discordBlack,
    url: "#",
  },
  {
    id: "1",
    title: "Twitter",
    iconUrl: twitter,
    url: "#",
  },
  {
    id: "2",
    title: "Instagram",
    iconUrl: instagram,
    url: "#",
  },
  {
    id: "3",
    title: "Telegram",
    iconUrl: telegram,
    url: "#",
  },
  {
    id: "4",
    title: "Facebook",
    iconUrl: facebook,
    url: "#",
  },
];
