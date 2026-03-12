#!/usr/bin/env python3
"""
    lidar and camera calibration
    usage:
        ./game.py <initial calibration file in yaml format> <cam_img in bmp format> <lidar_data>

    Key:
+ reset                   : KEY space
+ step setting            : KEY 1, 2, 3, 4 and 5 (1/10000, 1/1000, 1/100, 1/10, and 1)
+ rotate                  : KEY up, down rotating around camera x-axis
                          : KEY left, right rotating around camera y-axis
                          : KEY n and m rotating around camera z-axis
+ translate               : KEY w, s moving upwards and downwards
                          : KEY a, d moving leftwards and rightwards
                          : KEY z and x moving forwards and backwards
+ print current result    : KEY p
"""
import sys, math, pygame
# from operator import itemgetter
import pandas as pd
import numpy as np
import os 
import cv2
from matplotlib import cm
import matplotlib.pyplot as plt

def opencv_matrix(loader, node):
    mapping = loader.construct_mapping(node, deep=True)
    mat = np.array(mapping["data"])
    mat.resize(mapping["rows"], mapping["cols"])
    return mat

def opencv_matrix_representer(dumper, mat):
    mapping = {'rows': mat.shape[0], 'cols': mat.shape[1], 'dt': 'd', 'data': mat.reshape(-1).tolist()}
    return dumper.represent_mapping(u"tag:yaml.org, 2002:opencv-matrix", mapping)


def eulerAnglesToRotationMatrix(theta) :
    
    R_x = np.array([[1,         0,                  0                   ],
                    [0,         math.cos(theta[0]), -math.sin(theta[0]) ],
                    [0,         math.sin(theta[0]), math.cos(theta[0])  ]
                    ])
        
        
                    
    R_y = np.array([[math.cos(theta[1]),    0,      math.sin(theta[1])  ],
                    [0,                     1,      0                   ],
                    [-math.sin(theta[1]),   0,      math.cos(theta[1])  ]
                    ])
                
    R_z = np.array([[math.cos(theta[2]),    -math.sin(theta[2]),    0],
                    [math.sin(theta[2]),    math.cos(theta[2]),     0],
                    [0,                     0,                      1]
                    ])
                    
                    
    # R = np.dot(R_z, np.dot( R_y, R_x ))
    # R_t = np.dot( R_y,  R_z)
    # R = np.dot(R_x, R_t)
    R_t = np.dot(R_z, R_y)
    R = np.dot( R_t,R_x)
    return R 

def load_params(file_name):
    cv_file = cv2.FileStorage(file_name, cv2.FILE_STORAGE_READ) # 实例化一个 FileStorage
    extrinsic_mat = cv_file.getNode('CameraExtrinsicMat').mat()
    camera_matrix = cv_file.getNode('CameraMat').mat()
    distCoeffs = cv_file.getNode('DistCoeff').mat()
    rep_error = cv_file.getNode('ReprojectionError').real()
    print(extrinsic_mat)
    return camera_matrix, distCoeffs, extrinsic_mat, rep_error

def project_pts(lidar_pts, l2c_tf, intrinsic, distort, max_depth=20, min_depth=0.5, x_limit=1920, y_limit=1080):

    lidar_pts = np.concatenate((lidar_pts[:, 0: 3], np.ones((lidar_pts.shape[0], 1))), 1)

    cam_pts_3d = np.matmul(l2c_tf, lidar_pts.T)

    ind1 = cam_pts_3d[2, :] > min_depth
    ind2 = cam_pts_3d[2, :] < max_depth
    cam_pts_3d = cam_pts_3d[0: 3, ind1 & ind2].T

    cam_pts_2d, jac = cv2.projectPoints(np.array([cam_pts_3d]), np.identity(3), np.zeros((1, 3)), intrinsic, None)
    cam_pts_2d = cam_pts_2d[:, 0, :]
    I1 = cam_pts_2d[:, 0] < x_limit
    I2 = cam_pts_2d[:, 0] > 0
    I = I1 & I2
    cam_pts_2d = cam_pts_2d[I, :]
    cam_pts_3d = cam_pts_3d[I, :]

    I1 = cam_pts_2d[:, 1] < y_limit
    I2 = cam_pts_2d[:, 1] > 0
    I = I1 & I2
    cam_pts_2d = cam_pts_2d[I, :]
    cam_pts_3d = cam_pts_3d[I, :]
    return cam_pts_3d, cam_pts_2d

class ColorMap:
    start_color = ()
    end_color = ()
    start_map = 0
    end_map = 0
    color_dis = 0
    value_range = 0
    ratios = []

    def __init__(self, start_color, end_color, start_map, end_map):
        self.start_color = np.array(start_color)
        self.end_color = np.array(end_color)
        self.start_map = float(start_map)
        self.end_map = float(end_map)
        self.value_range = self.end_map - self.start_map
        self.ratio = (self.end_color - self.start_color) / self.value_range

    def __getitem__(self, value):
        value = max(value, self.start_map)
        value = min(value, self.end_map)
        color = self.start_color + (self.ratio * (value - self.start_map))
        return (int(color[0]), int(color[1]), int(color[2]))

class Background(pygame.sprite.Sprite):
    def __init__(self, image_file, location, camera_matrix, distortion_cofficients):
        pygame.sprite.Sprite.__init__(self)
        self.new_path = self.image_undistort(image_file, camera_matrix, distortion_cofficients)
        
        self.image = pygame.image.load(self.new_path)
        self.rect = self.image.get_rect()
        self.rect.left, self.rect.top = location
        
    def image_undistort(self, img_path, camera_matrix, distortion_cofficients):
        # 图像去畸变
        
        img = cv2.imread(img_path)
        (h, w, c) = img.shape
        #new_camera_matrix = cv2.getOptimalNewCameraMatrix(camera_matrix, distortion_cofficients, (w,h), alpha=0)[0]
        #mapx, mapy = cv2.initUndistortRectifyMap(camera_matrix, distortion_cofficients, None, new_camera_matrix, (w, h), 5)
        #undistort_img = cv2.remap(img, mapx, mapy, cv2.INTER_LINEAR)
        undistort_img = cv2.undistort(img, camera_matrix, distortion_cofficients, None, camera_matrix)
        undistort_img_path = img_path.replace('.jpg','_d.jpg')
        cv2.imwrite(undistort_img_path, undistort_img)
        # undistort_img = cv2.undistort(img, camera_matrix, distortion_cofficients, None, new_camera_matrix)
        return undistort_img_path

class Simulation:
    def __init__(self, input_dir, image_file, lidar_file, max_depth=20, min_depth=0.5):
        pygame.init()

        curr_dir = os.getcwd()
        self.output_dir = os.path.join(str(curr_dir) , os.path.splitext(input_dir)[0] + '_m.yaml')

        input_dir = curr_dir + '/' + input_dir
        image_file = curr_dir + '/' + image_file
        lidar_file = curr_dir + '/' + lidar_file

        
        self.cam_mats = {"left": None, "right": None}
        self.dist_coefs = {"left": None, "right": None}
        self.rect_rot = {"left": None, "right": None}
        self.proj_mats = {"left": None, "right": None}
        self.undistortion_map = {"left": None, "right": None}
        self.rectification_map = {"left": None, "right": None}

        self.lidar = pd.read_csv(lidar_file, header = None, sep = ' ', skiprows=11).values[:, 0: 3]
        self.cam_mats['left'], self.dist_coefs['left'], self.l2c, self.rep_error = load_params(input_dir)

        # self.cam_mats['left'], self.dist_coefs['left'], self.camtolidar, self.rep_error = load_params(input_dir)
        self.bg = Background(image_file, [0, 0], self.cam_mats['left'], self.dist_coefs['left'])
        img_tmp = cv2.imread(image_file)
        self.height, self.width = img_tmp.shape[: 2]
        self.max_depth = max_depth
        self.min_depth = min_depth

        # self.color_map = ColorMap((255, 0, 0), (0, 255, 255), self.min_depth, self.max_depth)
        self.color_map=plt.get_cmap('gist_ncar')(np.linspace(0, 1, int(self.max_depth-self.min_depth)))[:,:3]*255

        self.screen = pygame.display.set_mode((self.bg.rect.width, self.bg.rect.height))
        pygame.display.set_caption("Lidar Camera Calibration")

        self.clock = pygame.time.Clock()

    def rot_mul_rot(self, A, B):
        C = np.zeros((3, 3))
        for i in range(3):
            for j in range(3):
                for k in range(3):
                    C[i][j] += A[i][k] * B[k][j]
        return C

    def rot_mul_vec(self, A, B):
        C = np.zeros((3, 1))
        for i in range(3):
            for j in range(3):
                C[i] += A[i][j] * B[j]
        return C

    def rotX(self, a):
        R = np.array([[1, 0, 0, 0], [0, np.cos(a), -np.sin(a), 0], [0, np.sin(a), np.cos(a), 0], [0, 0, 0, 1]])
        self.rot = R.dot(self.rot)

    def rotY(self, a):
        R = np.array([[np.cos(a), 0, np.sin(a), 0], [0, 1, 0, 0], [-np.sin(a), 0, np.cos(a), 0], [0, 0, 0, 1]])
        self.rot = R.dot(self.rot)

    def rotZ(self, a):
        R = np.array([[np.cos(a), -np.sin(a), 0., 0], [np.sin(a), np.cos(a), 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]])
        self.rot = R.dot(self.rot)

    def reset(self):
        self.rot = self.l2c.copy()

    def get_new_matrix(self):
        return self.rot

    def rectify(self):
        cam_pts_3d, cam_pts_2d = project_pts(self.lidar, self.rot, self.cam_mats['left'], self.dist_coefs['left'], self.max_depth, self.min_depth, self.width, self.height)
        for i, pt in enumerate(cam_pts_2d):
            pygame.draw.circle(self.screen, self.color_map[int(cam_pts_3d[i, 2]-self.min_depth)], (int(pt[0]), int(pt[1])), 1, 0)

    def do_autoware_cv_yaml(self):
        # write file
        
        fn = self.output_dir
        f = cv2.FileStorage(fn, flags=1)
        a = self.get_new_matrix()
        a = np.asarray(a)
        f.write(name="CameraExtrinsicMat", val=a.reshape(4,4))
        f.write(name="CameraMat", val=self.cam_mats['left'])
        f.write(name="DistCoeff", val=self.dist_coefs['left'])
        f.release()
        with open(fn, 'a') as f:
            f.write("ImageSize: [" + str(self.width) + ", " + str(self.height) + "]\n")
            f.write("Reprojection Error: " + str(self.rep_error) + "\n")
        print("Wrote Autoware Calibration file in: " + fn)


    def run(self):
        """ Main Loop """
        angle_delta = [0, 0, 0]
        trans_delta = [0, 0, 0]
        step = 10
        self.reset()
        while 1:
            self.screen.fill([255, 255, 255])
            self.screen.blit(self.bg.image, self.bg.rect)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                if event.type == pygame.KEYDOWN:
                    # step setting
                    if event.key == pygame.K_1:
                        step = 10000
                    if event.key == pygame.K_2:
                        step = 1000
                    if event.key == pygame.K_3:
                        step = 100
                    if event.key == pygame.K_4:
                        step = 10
                    if event.key == pygame.K_5:
                        step = 1

                    # translate X
                    if event.key == pygame.K_d:
                        trans_delta[0] = +1.0 / step
                    if event.key == pygame.K_a:
                        trans_delta[0] = -1.0 / step

                    # translate Y
                    if event.key == pygame.K_s:
                        trans_delta[1] = +1.0 / step
                    if event.key == pygame.K_w:
                        trans_delta[1] = -1.0 / step

                    # translate Z
                    if event.key == pygame.K_z:
                        trans_delta[2] = -1.0 / step
                    if event.key == pygame.K_x:
                        trans_delta[2] = +1.0 / step

                    # rotate around X axis
                    if event.key == pygame.K_DOWN:
                        angle_delta[0] = -math.pi / step
                    if event.key == pygame.K_UP:
                        angle_delta[0] = +math.pi / step

                    # rotate around Y axis
                    if event.key == pygame.K_LEFT:
                        angle_delta[1] = -math.pi / step
                    if event.key == pygame.K_RIGHT:
                        angle_delta[1] = +math.pi / step

                    # rotate around Z axis
                    if event.key == pygame.K_n:
                        angle_delta[2] = +math.pi / step
                    if event.key == pygame.K_m:
                        angle_delta[2] = -math.pi / step

                    # reset to default
                    if event.key == pygame.K_SPACE:
                        self.reset()
                    print ('current step: ', 1.0 / step)

                if event.type == pygame.KEYUP:
                    # stop rotating
                    if event.key in {pygame.K_DOWN, pygame.K_UP}:
                        angle_delta[0] = 0
                    if event.key in {pygame.K_LEFT, pygame.K_RIGHT}:
                        angle_delta[1] = 0
                    if event.key in {pygame.K_n, pygame.K_m}:
                        angle_delta[2] = 0
                    # stop translate
                    if event.key in {pygame.K_w, pygame.K_s}:
                        trans_delta[1] = 0
                    if event.key in {pygame.K_a, pygame.K_d}:
                        trans_delta[0] = 0
                    if event.key in {pygame.K_z, pygame.K_x}:
                        trans_delta[2] = 0
                    if event.key == pygame.K_p:
                        # a = self.get_new_matrix()
                        # print (repr(a.flatten()))
                        self.do_autoware_cv_yaml()

            if angle_delta[0] != 0:
                self.rotX(angle_delta[0])
            if angle_delta[1] != 0:
                self.rotY(angle_delta[1])
            if angle_delta[2] != 0:
                self.rotZ(angle_delta[2])
            for i in range(3):
                self.rot[i, 3] += trans_delta[i]

            self.clock.tick(100)
            self.rectify()
            pygame.display.flip()

if __name__ == "__main__":
    if len(sys.argv) != 6:
        print (__doc__)
        sys.exit(2)
    Simulation(sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), float(sys.argv[5])).run()
