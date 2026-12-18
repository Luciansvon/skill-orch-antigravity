# Run from plugins/cadops with ruby <path>/probe_thicken.rb. No SketchUp session.
require File.expand_path('tests/support/sketchup_stub')
require File.expand_path('src/cadops_studio')
require File.expand_path('src/cadops_studio/api')
require File.expand_path('src/cadops_studio/ecosystem_bridge')
class Sketchup::Model
  alias active_entities entities # no edit context
end
class Geom::Vector3d
  def reverse = self.class.new(-x, -y, -z)
  def transform(t)
    raise 'probe assumes identity edit transform' unless t.to_a == Geom::Transformation.new.to_a
    self
  end
end
class Sketchup::Face
  def outer_loop = self
  def loops = [self]
  def reverse!
    vertices.reverse!
    self.normal = normal.reverse
  end
end
# The stock stub's explode ignores its transform. Capture the exact coordinates
# requested at add_instance, immediately before explode, without changing CadOps.
class Sketchup::Entities
  attr_reader :positions_mm
  alias original_add_instance add_instance
  def add_instance(definition, tr)
    @positions_mm = definition.entities.grep(Sketchup::Face).flat_map(&:vertices).map do |v|
      v.position.transform(tr).to_a.map { |a| (a * 25.4).round(7) }
    end
    original_add_instance(definition, tr)
  end
end
bad = 0
total = 0
[:api, :bridge].product(%w[out center in], [1.0, 1.5, 2.0, 2.031, 2.032, 2.033, 3.0, 18.0]).each do |via, direction, mm|
  m = Sketchup::Model.new
  points = [[50,20],[150,20],[150,120],[50,120]].map { |x,y| Geom::Point3d.new(x/25.4,y/25.4,0) }
  m.selection.set([m.entities.add_face(points)])
  result = if via == :api
             Bima::CadOps::API.apply_thicken(m, thickness_mm: mm, direction: direction)
           else
             Bima::CadOps::EcosystemBridge.handle_apply_thicken(m, {'thickness_mm'=>mm,'direction'=>direction})
           end
  raise result.inspect unless result['ok'] && result['face_count'] == 6
  raise 'undo contract' unless m.operations.map(&:first) == (via == :api ? [:start,:commit] : [])
  groups = m.entities.grep(Sketchup::Group)
  raise 'unexpected leftover group' unless groups.size == 1
  xyz = groups.first.entities.positions_mm.transpose
  dims = xyz.map { |a| (a.max - a.min).round(6) }
  expected = [100.0,100.0,mm]
  z0 = {'out'=>0, 'in'=>-mm, 'center'=>-mm/2}[direction]
  ok = dims == expected && xyz.map(&:min) == [50,20,z0]
  puts "#{ok ? 'PASS' : 'FAIL'} #{via} #{direction} expected_mm=#{expected.inspect} requested_mm=#{dims.inspect} x0_mm=#{xyz.first.min} ok=#{result['ok']}"
  total += 1
  bad += 1 unless ok
end
puts "cases=#{total} mismatches=#{bad} controls_passed=#{total-bad}"
exit(1) if bad > 0

