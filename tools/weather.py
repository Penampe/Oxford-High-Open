# SPDX-License-Identifier: GPL-3.0-or-later
"""Three surface studies for the Oxford High Open rain edition (Blender 5.3).

    blender -b Oxford-Open.blend --python-exit-code 1 -P tools/weather.py -- dry
    blender -b Oxford-dry.blend --python-exit-code 1 -P tools/weather.py -- clearing

The optional second argument is a new .blend output path. These are working
copies, not sanitized releases. From another Blender script, import this module
and call apply('dry'), apply('clearing') or apply('fresh') without saving.
The scenes share these materials. Lighting, sound and river water stay fixed.
"""
from pathlib import Path
import sys

import bpy


STATES = ('fresh', 'clearing', 'dry')


def _grey(x):
    return (x, x, x, 1.)


def _ramp(mat, label):
    nodes = [n for n in mat.node_tree.nodes if n.label == label and n.type == 'VALTORGB']
    if len(nodes) != 1 or len(nodes[0].color_ramp.elements) != 2:
        raise ValueError(f'Expected a two-stop ramp in {mat.name} / {label}')
    return nodes[0].color_ramp.elements


def _surfaces(index):
    # Move the waterline down the existing crown, wheel-track and gully field.
    # Roughness also controls the wet darkening in src/rain.py.
    for name in ('asphalt', 'patch', 'walk', 'stripe', 'yellow'):
        mat = bpy.data.materials[name]
        walk = name == 'walk'
        wet = (.382, .463, .089, .502) if walk else (.404, .496, .047, .352)
        damp = (.302, .436, .132, .618) if walk else (.332, .458, .078, .528)
        dry = (.382, .463, .702, .752) if walk else (.404, .496, .615, .681)
        # Each tuple contains two stop positions followed by the end colours.
        ramps = {
            'Wet aggregates • standing water': (wet, damp, dry),
            'Grain disappears under water': (
                (.405, .501, .006, .840), (.327, .452, .028, .867), (.405, .501, .840, .870)),
        }
        if name in ('asphalt', 'patch', 'walk'):
            ramps['Optical water film'] = (
                (.388, .465, 1., 0.), (.299, .388, .82, 0.), (.388, .465, 0., 0.))
            # Standing water can outlast the last drops.
            ramps['Concentric rings'] = (
                (.034, .181, 1., 0.), (.034, .181, 0., 0.), (.034, .181, 0., 0.))
        for label, presets in ramps.items():
            a, b = _ramp(mat, label)
            lo, hi, dark, light = presets[index]
            # Move the outside stop first. Blender sorts the stops on edits.
            stops = [(a, lo), (b, hi)]
            if lo > a.position:
                stops.reverse()
            for stop, position in stops:
                yield stop, 'position', position
            yield a, 'color', _grey(dark)
            yield b, 'color', _grey(light)

    # Mineral runoff and sheltered soot remain visible even in the dry state.
    masonry = 'ashlar block brick buff grit limestone pale stain stone stucco'.split()
    facades = [m for m in bpy.data.materials if m.name.startswith(('Queens / ', 'Univ / '))
               and m.name.endswith(' • runoff')]
    if not all(any(m.name.startswith(tag) for m in facades) for tag in ('Queens', 'Univ')):
        raise ValueError('Both college runoff materials are required')
    for mat in [bpy.data.materials[k] for k in masonry] + facades:
        a, b = _ramp(mat, 'Coal dust • runnels')
        yield a, 'color', ((.15, .145, .134, 1.), (.242, .233, .216, 1.), (.37, .351, .318, 1.))[index]
        bsdf = mat.node_tree.nodes['Principled BSDF']
        roughness = (.56, .635, .74)[index]
        socket = bsdf.inputs['Roughness']
        if socket.is_linked:
            mix = socket.links[0].from_node
            if mix.type != 'MIX_RGB' or mix.blend_type != 'MIX' or mix.inputs[1].is_linked:
                raise ValueError('Unexpected masonry roughness in ' + mat.name)
            yield mix.inputs[1], 'default_value', _grey(roughness)
        else:
            yield socket, 'default_value', roughness
        if mat in facades:
            runoff = bsdf.inputs['Base Color'].links[0].from_node
            if runoff.type != 'MIX_RGB' or runoff.blend_type != 'MULTIPLY' or runoff.inputs[0].is_linked:
                raise ValueError('Unexpected runoff in ' + mat.name)
            yield runoff.inputs[0], 'default_value', (1., .9, .77)[index]


def _matches(item, field, value):
    old = getattr(item, field)
    if isinstance(value, tuple):
        return all(abs(a - b) < 1e-6 for a, b in zip(old, value, strict=True))
    return abs(old - value) < 1e-6


def apply(state='fresh'):
    """Set the shared surfaces in memory. Return the number of changed values."""
    if state not in STATES:
        raise ValueError(f'Choose one of {STATES}')
    presets = [list(_surfaces(i)) for i in range(len(STATES))]
    if not any(all(_matches(*v) for v in settings) for settings in presets):
        raise ValueError('Surface controls were edited. Use an unmodified rain edition or a preset copy.')
    changes = [v for v in presets[STATES.index(state)] if not _matches(*v)]
    for item, field, value in changes:
        setattr(item, field, value)
    return len(changes)


def main():
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    if not 1 <= len(args) <= 2 or args[0] not in STATES or not bpy.data.filepath:
        raise ValueError('Open Oxford-Open.blend and use -- fresh|clearing|dry [output.blend]')
    out = Path(args[1]) if len(args) == 2 else Path(bpy.data.filepath).with_name(f'Oxford-{args[0]}.blend')
    if out.suffix.lower() != '.blend' or not out.parent.is_dir():
        raise ValueError('Choose a .blend path in an existing directory')
    if out.exists() or out.is_symlink():
        raise FileExistsError(out)
    print('Oxford surfaces', args[0], apply(args[0]), 'settings changed')
    status = bpy.ops.wm.save_as_mainfile(filepath=str(out.resolve()), copy=True, relative_remap=False)
    if 'FINISHED' not in status:
        raise RuntimeError(status)


if __name__ == '__main__':
    main()
