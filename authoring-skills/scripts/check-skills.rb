#!/usr/bin/env ruby
# Validate YAML frontmatter, folder-name match, descriptions, and relative links
# across SKILL.md and REVIEW.md files under a skills root (default: ~/.agents/skills).

require "yaml"

root = ARGV[0] || File.expand_path("~/.agents/skills")
real_root = File.realpath(root)
errors = []
checked = 0

Dir.glob(File.join(root, "*", "{SKILL,REVIEW}.md")).sort.each do |path|
  dir = File.dirname(path)
  if File.symlink?(dir) && !File.realpath(dir).start_with?(real_root + File::SEPARATOR)
    next
  end
  checked += 1
  folder = File.basename(dir)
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

if errors.empty?
  puts "OK: checked #{checked} files under #{root} (zero YAML or link errors)"
  exit 0
else
  errors.each { |e| warn "FAIL: #{e}" }
  exit 1
end
