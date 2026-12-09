import { fileURLToPath } from 'node:url';
import { FileSystemSkillProvider } from '@deepseek-ai/dsh-skill-filesystem';

export const name = 'produce-interactive-deck-dsh';
export const inject = ['skills'];

export function apply(ctx) {
  const bundledSkillDir = fileURLToPath(new URL('../skills/', import.meta.url));
  ctx.skills.registerProvider(control => new FileSystemSkillProvider(ctx, control, {
    providerName: name,
    bundledSkillDir,
    includeDefaultRoots: false,
    watch: false,
  }));
}
