import bpy
import mathutils as mu
import math

def get_material(name, color):
    if not name in bpy.data.materials.keys():
        material = bpy.data.materials.new(name=name)
        material.use_nodes = True
        material.node_tree.nodes["Principled BSDF"].inputs[0].default_value = color
        
    return bpy.data.materials[name]

class Segment():
    id = 0
    prev_segment = 0
    orientation = mu.Vector((1,0,0))
    rotation = mu.Matrix.Rotation(math.radians(0),4,'X')
    back_orientation = mu.Vector((0,0,-1))
    p = mu.Vector((0,0,0))
    state = 0
    def __init__(self, position, prev_segment, state,id):
        self.p = position
        self.prev_segment = prev_segment
        self.state = state
        self.id=id
    def create_model(self):
        #print("ID: ",self.id)
        translate = mu.Matrix.Translation((self.p.x,self.p.y,self.p.z))
        vertices = [ mu.Vector((-.5,-.5,-.5)), mu.Vector((-.5,.5,-.5)), mu.Vector((.5,-.5,-.5)), mu.Vector((.5,.5,-.5)),
                     mu.Vector((.5,-.5,.5)), mu.Vector((.5,.5,.5))]
        edges = []
        faces = [(0,1,3,2),(0,2,4),(1,3,5), (0,1,5,4),(2,3,5,4)]
        if self.prev_segment:
            
            rotate = mu.Matrix.Rotation(math.radians(-180),4,mu.Vector((0,0,-1)))
            #print(self.orientation @ rotate,"<-1")
            rotate = rotate @ mu.Matrix.Rotation(math.radians(90),4,mu.Vector((0,-1,0)))
            #print(self.orientation @ rotate,"<-2")
            
        else:
            rotate = mu.Matrix.Rotation(math.radians(self.state * 90),4,'Z')
            #print(rotate)
        
        
        self.orientation = rotate @ self.orientation
        self.back_orientation = self.back_orientation @ rotate
        #print(self.orientation,"<-3")
        if self.prev_segment:
            #print(self.prev_segment.rotation @ self.orientation,"<-")
            self.orientation = self.prev_segment.rotation @ self.orientation
        self.rotation = rotate
        #print(self.rotation)
        new_mesh = bpy.data.meshes.new('NewMesh')
        new_model = bpy.data.objects.new('Segment'+str(self.id), new_mesh)
        bpy.context.collection.objects.link(new_model)
        new_mesh.from_pydata(vertices,edges,faces)
        new_model.data.transform(rotate.to_4x4())
        
        if self.prev_segment:
            new_model.data.transform(self.prev_segment.rotation)
            self.rotation = self.prev_segment.rotation @ self.rotation
            new_model.data.transform(mu.Matrix.Rotation(math.radians(self.state * 90),4,self.prev_segment.orientation))
            self.rotation = mu.Matrix.Rotation(math.radians(self.state * 90),4,self.prev_segment.orientation) @ self.rotation
            self.orientation = mu.Matrix.Rotation(math.radians(self.state * 90),4,self.prev_segment.orientation) @ self.orientation
        #print(self.rotation)
        new_model.data.transform(translate)
        
        if self.id%2==0:
            new_model.active_material = get_material('White', (1,1,1,1))
        else:
            new_model.active_material = get_material('Black', (0,0,0,1))
        
        if self.id%3==0:
            new_model.data.materials.append(get_material('Red', (1,0,0,1)))
            new_model.data.polygons[3].material_index = 1
        if self.id%3==1:
            new_model.data.materials.append(get_material('Green', (0,1,0,1)))
            new_model.data.polygons[3].material_index = 1
        if self.id%3==2:
            new_model.data.materials.append(get_material('Yellow', (1,1,0,1)))
            new_model.data.polygons[3].material_index = 1
        
        bpy.context.view_layer.objects.active = new_model
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='DESELECT')
        bpy.ops.mesh.select_all()
        #bpy.ops.object.mode_set(mode='OBJECT')
        

class Snake():
    
    st = "0"
    segment_amount = 1
    def __init__(self, st):
        self.segment_amount = len(st)
        self.st=st
    def create_model(self):
        pos = mu.Vector((0,0,0))
        p_segm = 0
        for i in range(self.segment_amount):
            segment = Segment(pos, p_segm, int(self.st[i]),i)
            segment.create_model()
            pos = pos + segment.orientation
            p_segm = segment
        
    def join(self):
        bpy.ops.object.mode_set(mode='OBJECT')
        bpy.ops.object.select_by_type()
        bpy.context.view_layer.objects.active = bpy.data.objects['Segment0']
        bpy.ops.object.join()
        bpy.data.objects['Segment0'].name = "Snake"


#ARCH
#"0020020020"

#TRI
#"111313331113133311131333"
#11131333
#BALL
#"331311313311331311313311"
snake = Snake("331311313311331311313311")
snake.create_model()
snake.join()

print("")