#!/usr/bin/env ruby
# Validate YAML frontmatter, folder-name match, descriptions, relative links,
# and deterministic harness anti-patterns across skills and agent prompt files.

require "yaml"

root = ARGV[0] || File.expand_path("~/.agents/skills")
agents_root = ENV["AGENTS_ROOT"] || File.expand_path(File.join(root, ".."))
pi_agent_root = ENV["PI_AGENT_ROOT"] || File.expand_path("~/.pi/agent")
errors = []
warnings = []
checked = 0

def frontmatter(text)
  return nil unless text =~ /\A---\n(.*?)\n---/m
  YAML.safe_load($1)
rescue StandardError
  nil
end

def each_prose_line(text)
  in_fence = false
  text.lines.each_with_index do |line, index|
    if line.match?(/^\s*```/)
      in_fence = !in_fence
      next
    end
    next if in_fence
    yield line.gsub(/`[^`]*`/, ""), index + 1
  end
end

skill_files = Dir.glob(File.join(root, "*", "SKILL.md")).sort
review_files = Dir.glob(File.join(root, "*", "REVIEW.md")).sort
skill_catalog_chars = 0
skill_names = {}

(skill_files + review_files).sort.each do |path|
  checked += 1
  folder = File.basename(File.dirname(path))
  text = File.read(path)

  if path.end_with?("/SKILL.md")
    if text =~ /\A---\n(.*?)\n---/m
      begin
        fm = YAML.safe_load($1)
        if !fm.is_a?(Hash)
          errors << "#{folder}/SKILL.md: frontmatter must be a YAML mapping"
        else
          errors << "#{folder}/SKILL.md: name #{fm["name"].inspect} != folder #{folder.inspect}" unless fm["name"] == folder
          errors << "#{folder}/SKILL.md: empty description" if fm["description"].to_s.strip.empty?
          skill_catalog_chars += fm["description"].to_s.length + fm["name"].to_s.length + path.length
          skill_names[fm["name"].to_s] = path unless fm["name"].to_s.empty?

          meta = fm["metadata"]
          if meta.is_a?(Hash) && meta.key?("upstream")
            upstream = meta["upstream"]
            entries = upstream.is_a?(Array) ? upstream : [upstream]
            if !upstream.is_a?(Hash) && !upstream.is_a?(Array)
              errors << "#{folder}/SKILL.md: metadata.upstream must be a mapping or list of mappings"
            else
              entries.each do |entry|
                if !entry.is_a?(Hash)
                  errors << "#{folder}/SKILL.md: metadata.upstream entries must be mappings"
                  next
                end
                %w[repo path].each do |key|
                  errors << "#{folder}/SKILL.md: metadata.upstream.#{key} must be a non-empty string" if entry[key].to_s.strip.empty?
                end
                sha = entry["sha"].to_s
                errors << "#{folder}/SKILL.md: metadata.upstream.sha #{sha.inspect} must be 7-40 hex chars" unless sha =~ /\A[0-9a-f]{7,40}\z/i
              end
            end
          end
        end
      rescue => e
        errors << "#{folder}/SKILL.md: invalid YAML (#{e.message})"
      end
    else
      errors << "#{folder}/SKILL.md: missing YAML frontmatter"
    end
  end

  text.scan(/\[[^\]]+\]\(([^)]+)\)/).flatten.each do |link|
    next if link.start_with?("http://", "https://", "#")
    clean = link.split("#", 2).first
    next if clean.empty?
    target = File.expand_path(clean, File.dirname(path))
    errors << "#{folder}/#{File.basename(path)}: broken relative link #{link}" unless File.exist?(target)
  end

  retired = /\b(TASK\.md|start-build|matt-handoff|to-brief|agent-tasks|ahma-patterns|t3-interaction|hackathon\/REVIEW\.md)\b|## (Blockers|Taste)\b/
  if (m = text.match(retired))
    errors << "#{folder}/#{File.basename(path)}: retired term #{m[0].inspect} found"
  end

  if path.end_with?("/REVIEW.md")
    skill_path = File.join(File.dirname(path), "SKILL.md")
    if !File.exist?(skill_path) || !File.read(skill_path).include?("(REVIEW.md)")
      errors << "#{folder}/REVIEW.md: sibling SKILL.md does not link to (REVIEW.md)"
    end
  end
end

# Always-loaded context budget for control-repo Pi sessions: both AGENTS.md copies
# plus every active skill description, name, and location line. Pi deduplicates exact
# path strings, not symlinked duplicate files, so both copies consume prompt context.
agents_md = File.join(agents_root, "AGENTS.md")
pi_agents_md = File.join(pi_agent_root, "AGENTS.md")
agents_paths = [agents_md, pi_agents_md].select { |path| File.exist?(path) }.uniq
unless agents_paths.empty?
  max_chars = (ENV["ALWAYS_LOADED_MAX_CHARS"] || "16000").to_i
  warn_chars = (ENV["ALWAYS_LOADED_WARN_CHARS"] || "15000").to_i
  agents_chars = agents_paths.sum { |path| File.read(path).length }
  total = agents_chars + skill_catalog_chars
  agents_detail = agents_paths.map { |path| "#{path} #{File.read(path).length}" }.join(" + ")
  detail = "always-loaded context is #{total} chars (#{agents_detail} + skill catalog #{skill_catalog_chars})"
  if total > max_chars
    errors << "#{detail}, over hard cap #{max_chars}"
  elsif total > warn_chars
    warnings << "#{detail}, over warning threshold #{warn_chars}"
  end
end

# Uppercase effort boosters are anti-patterns outside code spans and fenced blocks.
boosters = /\b(MUST|CRITICAL|IMPORTANT|NEVER|ALWAYS)\b/
booster_files = []
booster_files << agents_md if File.exist?(agents_md)
booster_files.concat(skill_files)
booster_files.concat(Dir.glob(File.join(pi_agent_root, "agents", "*.md")).sort)
booster_files.uniq.each do |path|
  File.read(path).lines # force encoding errors close to the file being checked
  each_prose_line(File.read(path)) do |line, lineno|
    next unless line =~ boosters
    errors << "#{path}:#{lineno}: uppercase effort booster #{$1}"
  end
end

# Duplicate public names across the skill catalogs and Pi prompts cause routing drift.
name_sources = Hash.new { |h, k| h[k] = [] }
skill_names.each { |name, path| name_sources[name.downcase] << path }
Dir.glob(File.join(pi_agent_root, "skills", "*", "SKILL.md")).sort.each do |path|
  fm = frontmatter(File.read(path))
  name = fm.is_a?(Hash) && !fm["name"].to_s.empty? ? fm["name"].to_s : File.basename(File.dirname(path))
  name_sources[name.downcase] << path
end
Dir.glob(File.join(pi_agent_root, "prompts", "*.md")).sort.each do |path|
  name_sources[File.basename(path, ".md").downcase] << path
end
name_sources.each do |name, paths|
  next unless paths.length > 1
  errors << "duplicate skill/prompt name #{name.inspect}: #{paths.join(', ')}"
end

# Pi's static reviewer must use the shared review severity contract.
pi_agents_dir = File.join(pi_agent_root, "agents")
if File.directory?(pi_agents_dir)
  reviewer = File.join(pi_agents_dir, "reviewer.md")
  if File.exist?(reviewer)
    reviewer_text = File.read(reviewer)
    missing = ["## Severe", "## Warnings", "## Info"].reject do |heading|
      reviewer_text.lines.any? { |line| line.strip == heading }
    end
    errors << "#{reviewer}: missing required headings #{missing.join(', ')}" unless missing.empty?
  else
    errors << "#{reviewer}: missing reviewer agent definition"
  end
end

warnings.each { |w| warn "WARN: #{w}" }
if errors.empty?
  puts "OK: checked #{checked} files under #{root} (zero YAML, link, or harness lint errors)"
  exit 0
else
  errors.each { |e| warn "FAIL: #{e}" }
  exit 1
end
