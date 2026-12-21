// EBL fleet economy. Only these specific AeroIE recipes are replaced.
ServerEvents.recipes(event => {
  const tiers = ['lv', 'mv', 'hv', 'ev', 'iv', 'luv', 'zpm']
  const eu = [30, 120, 480, 1920, 7680, 30720, 122880]
  const mod = t => 'ebl_core:' + t + '_ship_module'
  const gt = (t, part) => 'gtceu:' + t + '_' + part
  event.shaped('ebl_core:data_terminal', [' G ', 'IRI', ' C '], {
    G: 'minecraft:glass_pane', I: 'minecraft:iron_ingot', R: 'minecraft:redstone', C: 'minecraft:copper_ingot'
  }).id('ebl_core:terminal')
  // Every recovered functional component has a matching conversion. Factories get twice the yield.
  tiers.forEach((t, i) => {
    const pairs = [['electric_motor', 'sensor'], ['electric_pump', 'electric_piston'],
                   ['conveyor_module', 'robot_arm'], ['field_generator', 'emitter']]
    pairs.forEach((pair, j) => {
      const a = gt(t, pair[0]), b = gt(t, pair[1])
      event.shapeless(mod(t), [a,b]).id('ebl_core:salvage_' + t + '_' + j)
      event.recipes.gtceu.assembler('ebl_module_' + t + '_' + j)
        .itemInputs(a,b,'2x minecraft:iron_ingot').itemOutputs('2x ' + mod(t))
        .duration(80 + 20*i).EUt(eu[i])
    })
    if (i > 0) event.shaped(mod(t), ['AA','AA'], {A:mod(tiers[i-1])}).id('ebl_core:upgrade_' + t)
  })
  // Distinct center ingredients and tier-specific module requirements prevent recipe collisions.
  const equipment = [
    ['control_seat',0,'minecart'],['linker',0,'compass'],['basic_screen',0,'glass'],
    ['small_energy_battery',0,'redstone_block'],['small_fueltank',0,'bucket'],
    ['basic_thruster',0,'piston'],['ammo_box',0,'chest'],['redstone_relay',0,'repeater'],
    ['vehicle_control_seat',0,'saddle'],['iff',0,'name_tag'],
    ['basic_vector_thruster',1,'sticky_piston'],['medium_energy_battery',1,'redstone_block'],
    ['medium_fueltank',1,'bucket'],['small_laser_turret',1,'amethyst_shard'],
    ['infra_knife_accelerator',1,'quartz'],['basic_missile_launcher',1,'dispenser'],
    ['basic_ciws',1,'observer'],['aeroie_custom_crafting_bench',1,'crafting_table'],
    ['medium_thruster',2,'piston'],['medium_laser_turret',2,'amethyst_shard'],
    ['particle_turret',2,'ender_pearl'],['shield_tool',2,'compass'],
    ['large_energy_battery',3,'redstone_block'],['large_fueltank',3,'bucket'],
    ['large_thruster',3,'piston'],['shield_generator',3,'shield'],
    ['heavy_laser_turret',4,'amethyst_shard'],['heavy_electromagnet_turret',4,'iron_block'],
    ['arc_emitter',4,'lightning_rod'],['cenix_plasma_cannon',4,'blaze_rod'],
    ['warp_data_chip',5,'ender_pearl']
  ]
  equipment.forEach(row => {
    const name=row[0], tier=tiers[row[1]], output='vsie:'+name
    // Only target the original recipe, including Create processing IDs in subdirectories.
    let source=name
    if (['medium_energy_battery','large_energy_battery','medium_fueltank','large_fueltank','heavy_laser_turret','medium_laser_turret'].includes(name)) source='mixing/'+name
    if (name==='small_energy_battery') source='sequenced_assembly/'+name
    event.remove({id:'vsie:'+source})
    event.shaped(output,[' M ','IXI',' M '],{M:mod(tier),I:'minecraft:iron_ingot',X:'minecraft:'+row[2]}).id('ebl_core:outfit_'+name)
  })
  // Endgame alternative for salvagers. GT's normal ZPM assembler production route remains valid.
  event.shaped('gtceu:zpm_assembler',['ZMZ','LAL','ZMZ'],{
    Z:mod('zpm'),M:mod('iv'),L:mod('luv'),A:'gtceu:iv_assembler'
  }).id('ebl_core:relay_assembler')
})
