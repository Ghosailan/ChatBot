import type { Language } from "@/types/chat";

export const SUGGESTED_QUESTIONS: string[] = [
  "نبذة عن زيرو",
  "خدمات زيرو",
  "التواصل",
  "الموارد البشرية",
  "الوظائف",
  "التدريب",
  "المطبعة",
];

export const UI_TEXT = {
  ar: {
    headerTitle: "مساعد ZERO",
    headerSubtitle: "نجيبك خلال ثوانٍ",
    welcomeMessage: "أهلًا بك 👋 أنا مساعد زيرو الذكي، تقدر تسألني عن خدماتنا، فروعنا، الوظائف، والتدريب.",
    inputPlaceholder: "اكتب سؤالك هنا...",
    sendAria: "إرسال",
    openAria: "فتح الدردشة",
    closeAria: "إغلاق الدردشة",
    callNow: "اتصل الآن",
    openLink: "فتح الرابط",
    errorNetwork: "تعذّر الاتصال بالخادم. تأكد من اتصالك بالإنترنت وحاول مرة أخرى.",
    errorTimeout: "استغرق الطلب وقتًا أطول من المتوقع. حاول مرة أخرى.",
    errorServer: "حدث خطأ غير متوقع من الخادم. فريقنا يعمل على ذلك، يرجى المحاولة لاحقًا.",
    errorInvalid: "لم نتمكن من معالجة هذا الطلب. حاول إعادة صياغة سؤالك.",
    retry: "إعادة المحاولة",
    newConversation: "بدء محادثة جديدة",
  },
  en: {
    headerTitle: "ZERO Assistant",
    headerSubtitle: "We reply within seconds",
    welcomeMessage: "Hi there 👋 I'm ZERO's AI assistant. Ask me about our services, branches, careers, or training.",
    inputPlaceholder: "Type your question...",
    sendAria: "Send",
    openAria: "Open chat",
    closeAria: "Close chat",
    callNow: "Call Now",
    openLink: "Open Link",
    errorNetwork: "Couldn't reach the server. Check your connection and try again.",
    errorTimeout: "The request took longer than expected. Please try again.",
    errorServer: "Something went wrong on our end. Please try again shortly.",
    errorInvalid: "We couldn't process that request. Try rephrasing your question.",
    retry: "Retry",
    newConversation: "Start new conversation",
  },
} as const satisfies Record<Language, Record<string, string>>;
