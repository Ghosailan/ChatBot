import { ChatWidget } from "@/components/chat";

/**
 * This page exists ONLY as a local preview so we can see the widget
 * rendered somewhere while building it. It intentionally contains no
 * chat-related state, props, or logic — proving that <ChatWidget />
 * truly needs nothing from its host page. This file is not part of the
 * deliverable that gets embedded into the ZERO website; only the
 * components/, hooks/, services/, types/, and utils/ folders are.
 */
export default function DemoHostPage() {
  return (
    <main className="min-h-screen bg-white">
      <div className="max-w-3xl mx-auto px-6 py-24 text-center">
        <h1 className="text-2xl font-bold text-zero-navy mb-3">صفحة معاينة محلية</h1>
        <p className="text-zero-gray">
          هذه الصفحة لعرض ومعاينة أداة الدردشة أثناء التطوير فقط. الأداة نفسها (أسفل يمين
          الشاشة) لا تعتمد على أي شيء من هذه الصفحة.
        </p>
      </div>
      <ChatWidget />
    </main>
  );
}
