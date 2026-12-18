# Run from plugins/cadops. Record which definition receives nonzero displacements.
require File.expand_path('tests/support/sketchup_stub')
require File.expand_path('src/cadops_studio')
require File.expand_path('src/cadops_studio/ecosystem_bridge')
class Sketchup::Entities
  attr_reader :moves
  def transform_by_vectors(vertices, vectors)
    raise 'bad vectors' unless vertices.size == vectors.size
    @moves = vectors.count { |v| v.length > 1e-8 }
    true
  end
end
bad = 0
[:direct, :nested].product(['reject', 'unique', 'shared', 'uniqe', nil]).each do |kind, policy|
  m = Sketchup::Model.new
  leaf = Sketchup::ComponentDefinition.new('Panel')
  leaf.entities.add_face([0,0,0],[4,0,0],[4,0,5],[0,0,5])
  identity = Geom::Transformation.new
  parent = leaf
  if kind == :nested
    parent = Sketchup::ComponentDefinition.new('Cabinet')
    panel = parent.entities.add_instance(leaf,identity)
  end
  a = m.entities.add_instance(parent,identity)
  b = m.entities.add_instance(parent,Geom::Transformation.translation([15,0,0]))
  get_leaf = ->(obj) { kind == :nested ? obj.definition.entities.grep(Sketchup::ComponentInstance).first : obj }
  path = (kind == :nested ? [a,panel] : [a]).map(&:persistent_id).join('.')
  options = {'mode'=>'shear','amount'=>10,'target_path'=>path, 'component_mode'=>policy}
  ctx = Bima::CadOps::InstanceResolver.resolve(m,target_path:path)
  begin
    r = Bima::CadOps::EcosystemBridge.handle_apply_deform(m,options)
    raise 'unexpected response' unless r.fetch('ok')
    outcome = 'success'
  rescue ArgumentError => e
    raise unless e.message.match?(/Shared component|component.mode|komponen/i)
    outcome = 'blocked'
  end
  first = get_leaf.call(a).definition.entities.moves.to_i
  other = get_leaf.call(b).definition.entities.moves.to_i
  ok = case policy
       when 'shared' then first > 0 && other > 0
       when 'unique' then other == 0 && (first > 0 || outcome == 'blocked')
       else outcome == 'blocked' && first == 0 && other == 0
       end
  puts "#{ok ? 'PASS' : 'FAIL'} #{kind} mode=#{policy.inspect} shared_flag=#{ctx.shared_definition} result=#{outcome} nonzero_vectors_target=#{first} nonzero_vectors_on_sibling_definition=#{other}"
  bad += 1 unless ok
end
puts "cases=10 mismatches=#{bad}"
exit(1) if bad > 0

