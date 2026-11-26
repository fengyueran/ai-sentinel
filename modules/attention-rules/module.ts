import { defineModule } from "@aihot/contracts/modules";

export default defineModule({
  name: "attention-rules",
  pages: [
    { path: "attention-rules", file: "web/attention-rules.tsx", admin: true, nav: "关注规则" },
  ],
  apiPaths: [/^\/api\/admin\/attention-rules$/],
});
